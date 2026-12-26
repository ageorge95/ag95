"""Builds standalone DataTable review pages for the PlotlyRelated demo scripts."""

from __future__ import annotations

import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from django.template import Context, Engine
from django.utils.html import escape

_TEMPLATES_DIR = Path(__file__).resolve().parents[2] / 'TemplatesHtml'
_OUTPUT_DIR = Path(__file__).resolve().parent / '_output'

_CELL_STYLE = ('white-space:normal;word-break:break-word;overflow-wrap:break-word;'
               'text-align:left;vertical-align:top;')
_GRAPH_STYLE = 'width:100%;white-space:normal;text-align:left;vertical-align:top;'
_BULLET_LIST_STYLE = 'margin:0;padding-left:18px;text-align:left;'
_COLUMN_WIDTHS = ('4%', '16%', '30%', '50%')
_LENGTH_MENU = (10, 25, 50, 100)


def _page_length(row_count: int) -> str:
    """Smallest standard DataTables length-menu option that shows every row."""
    for option in _LENGTH_MENU:
        if option >= row_count:
            return str(option)
    return str(((row_count + 99) // 100) * 100)


@dataclass(frozen=True)
class DemoCase:
    """One review case: its name, reviewer instructions, and a Plotly HTML fragment."""
    name: str
    what_to_inspect: str | Sequence[str]
    figure_html: str


@dataclass(frozen=True)
class DemoSection:
    """One table/suite of review cases."""
    title: str
    cases: Sequence[DemoCase]
    subtitle: str | Sequence[str] = ''


def _html_text(value: str | Sequence[str]) -> str:
    """Escape plain text for insertion into a trusted-HTML template cell."""
    if isinstance(value, str):
        return escape(value).replace('\r\n', '\n').replace('\n', '<br>')
    items = ''.join(f'<li>{_html_text(item)}</li>' for item in value)
    return f'<ul style="{_BULLET_LIST_STYLE}">{items}</ul>'


def _cell(text: str, *, graph: bool = False) -> dict[str, str]:
    style = _GRAPH_STYLE if graph else _CELL_STYLE
    return {'text_color': 'black',
            'text': f'<div style="{style}">{text}</div>'}


def _build_table(table_id: str, section: DemoSection) -> dict:
    cases = tuple(section.cases)
    if not cases:
        raise ValueError(f'Section "{section.title}" has no cases')
    rows = [
        [_cell(str(index)),
         _cell(_html_text(case.name)),
         _cell(_html_text(case.what_to_inspect)),
         _cell(case.figure_html, graph=True)]
        for index, case in enumerate(cases, 1)
    ]
    return {
        'table_id': table_id,
        'table_title': section.title,
        'table_subtitle': _html_text(section.subtitle),
        'headers': ['#', 'Case', 'What to inspect', 'Graph'],
        'column_widths': _COLUMN_WIDTHS,
        'restrict_width_columns': str([]),
        # Strings avoid Django's number localization (which needs global settings configured).
        'order': {'columnID': '0', 'direction': 'asc'},
        'pageLength': _page_length(len(cases)),
        'rows': rows,
    }


def render_demo_page(*,
                     page_title: str,
                     output_filename: str,
                     sections: Sequence[DemoSection],
                     open_browser: bool = True) -> Path:
    """Render review sections with DataTableFull_template.html, write HTML and open it."""
    if not sections:
        raise ValueError('At least one section is required')

    engine = Engine(dirs=[str(_TEMPLATES_DIR)], autoescape=True)
    template = engine.get_template('DataTableFull_template.html')
    tables = [_build_table(f'demo_table_{i}', section)
              for i, section in enumerate(sections)]
    html = template.render(Context({'page_title': page_title,
                                    'tables': tables}))

    _OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = _OUTPUT_DIR / output_filename
    output_path.write_text(html, encoding='utf-8')
    if open_browser:
        webbrowser.open(output_path.resolve().as_uri())
    return output_path
