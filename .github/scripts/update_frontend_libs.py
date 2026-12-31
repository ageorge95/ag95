#!/usr/bin/env python3
"""Check the CDN-pinned frontend libraries in DataTableFull_template.html.

The template pins four CDN URLs (jQuery, DataTables CSS, DataTables JS and
Plotly.js).  This script:

  1. parses those *exact* URL patterns and asserts the expected match counts
     (jQuery 1, DataTables CSS+JS 2 with one shared version, Plotly 1),
  2. asks the npm registry for the latest version of the corresponding
     packages (``jquery``, ``datatables.net`` and ``plotly.js-dist-min``),
  3. compares stable ``X.Y.Z`` versions as numeric tuples (prerelease or
     otherwise unexpected versions are rejected loudly),
  4. verifies every *new* CDN URL is reachable (HEAD, with a ranged-GET
     fallback when HEAD is rejected),
  5. rewrites the exact URL strings in place, preserving every other byte of
     the template (including CRLF line endings and Django template syntax),
  6. renders a Markdown PR body and signals ``has_updates`` through
     ``$GITHUB_OUTPUT``.

The script is intentionally standard-library only so the ubuntu runner's
system ``python3`` can execute it without any setup step.

Exit codes:
  0  success (updates were applied, or every pin is already current)
  1  the template shape changed, a version is unexpected, or a network/CDN
     check failed -- no template write is performed in those cases
  2  invalid command line arguments (argparse default)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlsplit

# --------------------------------------------------------------------------- #
# Constants
# --------------------------------------------------------------------------- #

SCRIPT_FILE = Path(__file__).resolve()
# <repo>/.github/scripts/update_frontend_libs.py -> parents[2] is the repo root.
REPO_ROOT = SCRIPT_FILE.parents[2]
DEFAULT_TEMPLATE = (
    REPO_ROOT / "ag95" / "TemplatesHtml" / "DataTableFull_template.html"
)
# Display path used inside the generated PR body.
TEMPLATE_REL_PATH = "ag95/TemplatesHtml/DataTableFull_template.html"

DEFAULT_REGISTRY_BASE = "https://registry.npmjs.org"
DEFAULT_TIMEOUT = 20.0
USER_AGENT = "ag95-frontend-lib-updater/1.0 (+https://github.com/ageorge95/ag95)"

# Strict stable release: exactly major.minor.patch, all digits.
VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")

# A conservative URL token: stops at whitespace, quotes, angle brackets and
# closing parentheses so it works inside HTML attributes and JS strings.
URL_RE = re.compile(r"https?://[^\s\"'<>)]+")

# CDN hosts that carry the libraries this script manages.
KNOWN_CDN_HOSTS = (
    "cdnjs.cloudflare.com",
    "cdn.datatables.net",
    "cdn.plot.ly",
)


# --------------------------------------------------------------------------- #
# Data model
# --------------------------------------------------------------------------- #


class UpdateError(Exception):
    """A user-facing failure: the automation must stop loudly."""


@dataclass(frozen=True)
class UrlSpec:
    """One exact CDN URL shape managed by this script."""

    key: str
    label: str
    pattern: "re.Pattern[str]"
    expected: int  # exact number of matches the template must contain


@dataclass(frozen=True)
class LibraryUnit:
    """A versioned library unit.

    DataTables CSS and JS are two URL specs that must always carry the same
    version and are therefore presented/updated as a single unit.
    """

    key: str
    label: str
    package: str  # npm package used as the latest-version source
    spec_keys: Tuple[str, ...]


# The four exact URL shapes currently pinned in the template (lines 5-8).
URL_SPECS: Tuple[UrlSpec, ...] = (
    UrlSpec(
        key="jquery",
        label="jQuery",
        pattern=re.compile(
            r"https://cdnjs\.cloudflare\.com/ajax/libs/jquery/"
            r"(?P<version>\d+\.\d+\.\d+)/jquery\.min\.js"
        ),
        expected=1,
    ),
    UrlSpec(
        key="datatables_css",
        label="DataTables CSS",
        pattern=re.compile(
            r"https://cdn\.datatables\.net/"
            r"(?P<version>\d+\.\d+\.\d+)/css/"
            r"dataTables\.dataTables\.min\.css"
        ),
        expected=1,
    ),
    UrlSpec(
        key="datatables_js",
        label="DataTables JS",
        pattern=re.compile(
            r"https://cdn\.datatables\.net/"
            r"(?P<version>\d+\.\d+\.\d+)/js/dataTables\.min\.js"
        ),
        expected=1,
    ),
    UrlSpec(
        key="plotly",
        label="Plotly.js",
        pattern=re.compile(
            r"https://cdn\.plot\.ly/plotly-"
            r"(?P<version>\d+\.\d+\.\d+)\.min\.js"
        ),
        expected=1,
    ),
)

SPEC_BY_KEY: Dict[str, UrlSpec] = {spec.key: spec for spec in URL_SPECS}

# Update units (one row in the PR body / one npm lookup each).
LIBRARY_UNITS: Tuple[LibraryUnit, ...] = (
    LibraryUnit(
        key="jquery",
        label="jQuery",
        package="jquery",
        spec_keys=("jquery",),
    ),
    LibraryUnit(
        key="datatables",
        label="DataTables (CSS + JS, updated together)",
        package="datatables.net",
        spec_keys=("datatables_css", "datatables_js"),
    ),
    LibraryUnit(
        key="plotly",
        label="Plotly.js",
        package="plotly.js-dist-min",
        spec_keys=("plotly",),
    ),
)

# Total number of managed CDN URLs the template must contain
# (jQuery 1 + DataTables CSS/JS 2 + Plotly 1).
EXPECTED_TOTAL_URLS = sum(spec.expected for spec in URL_SPECS)


@dataclass
class PlannedUpdate:
    unit: LibraryUnit
    current: str
    latest: str
    bump: str  # "major" | "minor" | "patch" | "current" | "ahead"
    changed: bool


# --------------------------------------------------------------------------- #
# Version helpers
# --------------------------------------------------------------------------- #


def parse_stable_version(version: str, what: str) -> Tuple[int, int, int]:
    match = VERSION_RE.match(version)
    if not match:
        raise UpdateError(
            f"{what} version {version!r} is not a stable X.Y.Z release; "
            "refusing to compare prerelease/unexpected versions."
        )
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def bump_kind(current: str, latest: str) -> str:
    cur = parse_stable_version(current, "pinned")
    lat = parse_stable_version(latest, "latest")
    if lat > cur:
        if lat[0] > cur[0]:
            return "major"
        if lat[1] > cur[1]:
            return "minor"
        return "patch"
    if lat < cur:
        # The pin is newer than the npm "latest" dist-tag (unusual). Never
        # downgrade; surface it as its own state.
        return "ahead"
    return "current"


# --------------------------------------------------------------------------- #
# Template parsing / rewriting
# --------------------------------------------------------------------------- #


def parse_template(content: str) -> Dict[str, List[Tuple[str, str]]]:
    """Return ``{spec_key: [(url, version), ...]}`` after strict validation.

    Raises :class:`UpdateError` if the template no longer matches the expected
    shape, so the automation cannot silently stop detecting updates.
    """
    found: Dict[str, List[Tuple[str, str]]] = {
        spec.key: [] for spec in URL_SPECS
    }

    for url in URL_RE.findall(content):
        host = urlsplit(url).netloc.lower()
        if host not in KNOWN_CDN_HOSTS:
            continue

        matched: Optional[UrlSpec] = None
        for spec in URL_SPECS:
            match = spec.pattern.fullmatch(url)
            if match is not None:
                matched = spec
                found[spec.key].append((url, match.group("version")))
                break

        if matched is None:
            raise UpdateError(
                "Template contains a CDN URL on a managed host that does not "
                "match any known pinned pattern:\n"
                f"    {url}\n"
                "The template shape likely changed; update URL_SPECS in "
                ".github/scripts/update_frontend_libs.py."
            )

    for spec in URL_SPECS:
        entries = found[spec.key]
        if len(entries) != spec.expected:
            raise UpdateError(
                f"Expected {spec.expected} occurrence(s) of the {spec.label} "
                f"URL pattern, found {len(entries)}. The template shape "
                "changed; refusing to continue."
            )
        for _url, version in entries:
            parse_stable_version(version, f"pinned {spec.label}")

    total = sum(len(entries) for entries in found.values())
    if total != EXPECTED_TOTAL_URLS:
        raise UpdateError(
            f"Expected {EXPECTED_TOTAL_URLS} managed CDN URL(s) in total "
            f"(jQuery 1, DataTables 2, Plotly 1), found {total}."
        )

    dt_css_version = found["datatables_css"][0][1]
    dt_js_version = found["datatables_js"][0][1]
    if dt_css_version != dt_js_version:
        raise UpdateError(
            "DataTables CSS and JS are pinned to different versions: "
            f"CSS={dt_css_version}, JS={dt_js_version}. They must be updated "
            "together to one shared version."
        )

    return found


def build_new_content(
    content: str,
    found: Dict[str, List[Tuple[str, str]]],
    plan: List[PlannedUpdate],
    timeout: float,
) -> Tuple[str, List[Tuple[str, str, str]]]:
    """Validate new URLs and return ``(new_content, replacements)``.

    ``replacements`` is a list of ``(old_url, new_url, spec_key)``.  All CDN
    reachability checks happen *before* the returned content is written.
    """
    changed = [item for item in plan if item.changed]

    # Build every exact URL replacement first.
    replacements: List[Tuple[str, str, str]] = []
    for item in changed:
        for spec_key in item.unit.spec_keys:
            spec = SPEC_BY_KEY[spec_key]
            old_url, old_version = found[spec_key][0]
            new_url = old_url.replace(old_version, item.latest, 1)
            if new_url == old_url:
                raise UpdateError(
                    f"Could not substitute version {item.latest} into {old_url}"
                )
            # The rewritten URL must still match the exact pattern and carry
            # the planned latest version.
            match = spec.pattern.fullmatch(new_url)
            if match is None or match.group("version") != item.latest:
                raise UpdateError(
                    f"Rewritten URL failed pattern validation: {new_url}"
                )
            replacements.append((old_url, new_url, spec_key))

    # Verify every new CDN URL is reachable before touching the template.
    for old_url, new_url, _spec_key in replacements:
        method = verify_cdn_url(new_url, timeout)
        print(f"  CDN check OK ({method}): {new_url}")

    new_content = content
    for old_url, new_url, _spec_key in replacements:
        occurrences = new_content.count(old_url)
        if occurrences != 1:
            raise UpdateError(
                f"Expected exactly one occurrence of {old_url}, found "
                f"{occurrences}; refusing ambiguous replacement."
            )
        new_content = new_content.replace(old_url, new_url, 1)

    return new_content, replacements


# --------------------------------------------------------------------------- #
# Network: npm registry + CDN reachability
# --------------------------------------------------------------------------- #


def _request_headers() -> Dict[str, str]:
    return {
        "User-Agent": USER_AGENT,
        "Accept": "application/json, text/plain, */*",
    }


def fetch_latest_version(
    package: str, registry_base: str, timeout: float
) -> str:
    url = f"{registry_base.rstrip('/')}/{package}/latest"
    request = urllib.request.Request(url, headers=_request_headers(), method="GET")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise UpdateError(
            f"Registry request for {package!r} failed: HTTP {exc.code} ({url})"
        ) from exc
    except urllib.error.URLError as exc:
        raise UpdateError(
            f"Registry request for {package!r} failed: {exc.reason} ({url})"
        ) from exc
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise UpdateError(
            f"Registry response for {package!r} was not valid JSON: {exc}"
        ) from exc

    if not isinstance(payload, dict) or not isinstance(
        payload.get("version"), str
    ):
        raise UpdateError(
            f"Registry response for {package!r} has no string 'version' field."
        )

    version = payload["version"]
    # Strict validation happens here so a prerelease dist-tag can never drive
    # a surprising rewrite.
    parse_stable_version(version, f"latest {package}")
    return version


def verify_cdn_url(url: str, timeout: float) -> str:
    """Return the method that succeeded (``HEAD`` or ``GET-range``).

    2xx/3xx responses are success (redirects are followed by urllib).  A HEAD
    rejected with 403/405 falls back to a ranged GET.  Any other failure
    raises :class:`UpdateError`.
    """
    head_request = urllib.request.Request(
        url, headers=_request_headers(), method="HEAD"
    )
    try:
        with urllib.request.urlopen(head_request, timeout=timeout) as response:
            if 200 <= response.status < 400:
                return "HEAD"
            raise UpdateError(
                f"CDN URL check returned unexpected status {response.status}: {url}"
            )
    except urllib.error.HTTPError as exc:
        if exc.code not in (403, 405):
            raise UpdateError(
                f"CDN URL check failed for {url}: HTTP {exc.code}"
            ) from exc
        # HEAD explicitly rejected -> fall through to a ranged GET.
    except urllib.error.URLError as exc:
        raise UpdateError(
            f"CDN URL check failed for {url}: {exc.reason}"
        ) from exc

    get_headers = dict(_request_headers())
    get_headers["Range"] = "bytes=0-0"
    get_request = urllib.request.Request(
        url, headers=get_headers, method="GET"
    )
    try:
        with urllib.request.urlopen(get_request, timeout=timeout) as response:
            if 200 <= response.status < 400:
                # Touch the stream briefly so a server that ignored Range does
                # not force us to download the whole asset before closing.
                response.read(1)
                return "GET-range"
            raise UpdateError(
                f"CDN ranged-GET check returned unexpected status "
                f"{response.status}: {url}"
            )
    except urllib.error.HTTPError as exc:
        raise UpdateError(
            f"CDN ranged-GET check failed for {url}: HTTP {exc.code}"
        ) from exc
    except urllib.error.URLError as exc:
        raise UpdateError(
            f"CDN ranged-GET check failed for {url}: {exc.reason}"
        ) from exc


# --------------------------------------------------------------------------- #
# Planning + PR body + outputs
# --------------------------------------------------------------------------- #


def build_plan(
    found: Dict[str, List[Tuple[str, str]]],
    registry_base: str,
    timeout: float,
) -> List[PlannedUpdate]:
    plan: List[PlannedUpdate] = []
    for unit in LIBRARY_UNITS:
        current_versions = {found[key][0][1] for key in unit.spec_keys}
        if len(current_versions) != 1:
            raise UpdateError(
                f"{unit.label} specs do not share one pinned version: "
                f"{sorted(current_versions)}"
            )
        current = current_versions.pop()
        latest = fetch_latest_version(unit.package, registry_base, timeout)
        kind = bump_kind(current, latest)
        plan.append(
            PlannedUpdate(
                unit=unit,
                current=current,
                latest=latest,
                bump=kind,
                changed=kind in ("major", "minor", "patch"),
            )
        )
    return plan


def workflow_run_url() -> Optional[str]:
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    repository = os.environ.get("GITHUB_REPOSITORY")
    run_id = os.environ.get("GITHUB_RUN_ID")
    if repository and run_id:
        return f"{server.rstrip('/')}/{repository}/actions/runs/{run_id}"
    return None


def render_pr_body(plan: List[PlannedUpdate]) -> str:
    changed = [item for item in plan if item.changed]
    if not changed:
        raise UpdateError("Cannot render a PR body without any updates.")

    lines: List[str] = []
    lines.append("## Frontend CDN library updates")
    lines.append("")
    lines.append(
        "This pull request was opened automatically after checking the "
        "versions pinned in "
        f"`{TEMPLATE_REL_PATH}` against the npm registry."
    )
    lines.append("")
    lines.append("| Library | Pinned | Latest | Update |")
    lines.append("| --- | --- | --- | --- |")
    for item in changed:
        library_link = (
            f"[{item.unit.label}]"
            f"(https://www.npmjs.com/package/{item.unit.package})"
        )
        if item.bump == "major":
            bump_cell = "**major** :warning:"
        else:
            bump_cell = item.bump
        lines.append(
            f"| {library_link} | `{item.current}` | `{item.latest}` "
            f"| {bump_cell} |"
        )
    lines.append("")

    current_items = [item for item in plan if item.bump == "current"]
    ahead_items = [item for item in plan if item.bump == "ahead"]
    if current_items:
        lines.append(
            "Already up to date: "
            + ", ".join(
                f"{item.unit.label} `{item.current}`" for item in current_items
            )
            + "."
        )
        lines.append("")
    if ahead_items:
        lines.append(
            "Note: the following pins are newer than the npm `latest` "
            "dist-tag and were intentionally **not** downgraded: "
            + ", ".join(
                f"{item.unit.label} `{item.current}` (registry latest "
                f"`{item.latest}`)"
                for item in ahead_items
            )
            + "."
        )
        lines.append("")

    has_major = any(item.bump == "major" for item in changed)
    plotly_major = any(
        item.unit.key == "plotly" and item.bump == "major" for item in changed
    )
    if has_major:
        lines.append(
            "> :warning: This PR contains a **major** version bump, which "
            "may include breaking changes."
        )
    if plotly_major:
        lines.append(
            "> :chart_with_upwards_trend: The **Plotly.js major upgrade** "
            "can change chart rendering, interactions and resizing -- "
            "check every Plotly graph carefully."
        )
    if has_major or plotly_major:
        lines.append("")

    lines.append("### What changed")
    lines.append("")
    lines.append(
        f"- Only the CDN version strings in `{TEMPLATE_REL_PATH}` "
        "(`<script>`/`<link>` tags) were rewritten; all other template "
        "content, including Django template syntax and line endings, is "
        "unchanged."
    )
    lines.append(
        "- DataTables CSS and JS are pinned to the same version and are "
        "always updated **together**."
    )
    lines.append(
        "- Latest versions come from the npm registry "
        "(`jquery`, `datatables.net`, `plotly.js-dist-min`); versions are "
        "compared as numeric `X.Y.Z` tuples and prerelease versions are "
        "rejected."
    )
    lines.append(
        "- Every new CDN URL was verified reachable before this PR was "
        "opened."
    )
    lines.append("")
    lines.append("### Reviewer check")
    lines.append("")
    lines.append(
        "Please do a quick page/render check of pages using "
        "`DataTableFull_template.html` before merging:"
    )
    lines.append("")
    lines.append(
        "- [ ] Pages load with no new browser console / network errors."
    )
    lines.append(
        "- [ ] DataTables styling, sorting, search and pagination work "
        "(CSS and JS versions match)."
    )
    lines.append(
        "- [ ] Plotly charts render, respond and resize correctly."
    )
    lines.append(
        "- [ ] Extra attention given to major bumps and any Plotly.js change."
    )
    lines.append("")

    run_url = workflow_run_url()
    if run_url:
        lines.append(f"Workflow run: {run_url}")
        lines.append("")
    lines.append("---")
    lines.append(
        "_Generated by `.github/workflows/check-frontend-libs.yml` and "
        "`.github/scripts/update_frontend_libs.py`._"
    )
    lines.append("")
    return "\n".join(lines)


def write_github_output(
    explicit_path: Optional[Path], values: Dict[str, str]
) -> Optional[Path]:
    """Append simple ``key=value`` lines to the GitHub output file.

    Values are always single-line scalars (no heredocs / multiline output
    pitfalls).  Returns the path written, if any.
    """
    path: Optional[Path] = explicit_path
    if path is None:
        env_path = os.environ.get("GITHUB_OUTPUT")
        if env_path:
            path = Path(env_path)

    for key, value in values.items():
        if "\n" in value or "\r" in value:
            # Defensive: the workflow relies on scalar outputs.
            raise UpdateError(
                f"Refusing to write multiline GitHub output for {key!r}."
            )

    if path is not None:
        with open(path, "a", encoding="utf-8", newline="\n") as handle:
            for key, value in values.items():
                handle.write(f"{key}={value}\n")

    # Mirror to the job log so runs without GITHUB_OUTPUT are still legible.
    for key, value in values.items():
        print(f"[github-output] {key}={value}")
    return path


# --------------------------------------------------------------------------- #
# Main entry point
# --------------------------------------------------------------------------- #


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Detect newer CDN-pinned frontend library versions in "
            "DataTableFull_template.html and prepare an automation PR."
        )
    )
    parser.add_argument(
        "--template",
        type=Path,
        default=DEFAULT_TEMPLATE,
        help="Path to DataTableFull_template.html (default: repo copy).",
    )
    parser.add_argument(
        "--body-file",
        type=Path,
        default=None,
        help="If updates exist, write the Markdown PR body to this file.",
    )
    parser.add_argument(
        "--github-output",
        type=Path,
        default=None,
        help=(
            "File to append has_updates/updates_count/major_count to "
            "(defaults to $GITHUB_OUTPUT)."
        ),
    )
    parser.add_argument(
        "--registry-base",
        default=os.environ.get(
            "FRONTEND_LIBS_REGISTRY_BASE", DEFAULT_REGISTRY_BASE
        ),
        help="npm registry base URL (mainly useful for testing/mirrors).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help="Network timeout in seconds.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help=(
            "Fetch, validate and render as usual, but do not modify the "
            "template file."
        ),
    )
    return parser.parse_args(argv)


def run(args: argparse.Namespace) -> int:
    template_path: Path = args.template
    if not template_path.is_file():
        raise UpdateError(f"Template file not found: {template_path}")

    # newline="" disables all newline translation on read AND write, so the
    # file's original CRLF/LF bytes are preserved exactly.
    with open(template_path, "r", encoding="utf-8", newline="") as handle:
        content = handle.read()

    found = parse_template(content)
    plan = build_plan(found, args.registry_base, args.timeout)
    changed = [item for item in plan if item.changed]

    print(f"Template: {template_path}")
    for item in plan:
        if item.changed:
            print(
                f"  UPDATE {item.unit.label}: {item.current} -> "
                f"{item.latest} ({item.bump})"
            )
        else:
            print(
                f"  ok     {item.unit.label}: {item.current} "
                f"(registry latest {item.latest}, {item.bump})"
            )

    if not changed:
        write_github_output(
            args.github_output,
            {"has_updates": "false", "updates_count": "0", "major_count": "0"},
        )
        print("All managed frontend libraries are already at their latest.")
        return 0

    new_content, _replacements = build_new_content(
        content, found, plan, args.timeout
    )

    # Validate the rewritten content parses to exactly the planned versions.
    reparsed = parse_template(new_content)
    for item in changed:
        for spec_key in item.unit.spec_keys:
            rewritten_version = reparsed[spec_key][0][1]
            if rewritten_version != item.latest:
                raise UpdateError(
                    f"Post-rewrite verification failed for {spec_key}: "
                    f"expected {item.latest}, found {rewritten_version}."
                )

    body = render_pr_body(plan)
    if args.body_file is not None:
        args.body_file.parent.mkdir(parents=True, exist_ok=True)
        args.body_file.write_text(body, encoding="utf-8", newline="\n")
        print(f"PR body written to: {args.body_file}")

    if args.dry_run:
        print("Dry run: template was NOT modified.")
    else:
        with open(template_path, "w", encoding="utf-8", newline="") as handle:
            handle.write(new_content)
        print(f"Template updated: {template_path}")

    major_count = sum(1 for item in changed if item.bump == "major")
    write_github_output(
        args.github_output,
        {
            "has_updates": "true",
            "updates_count": str(len(changed)),
            "major_count": str(major_count),
        },
    )
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    try:
        return run(args)
    except UpdateError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
