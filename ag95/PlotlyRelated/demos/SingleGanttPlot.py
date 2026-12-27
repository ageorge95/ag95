"""Manual-review page for SinglePlot.return_html_GanttPlot."""

from datetime import datetime, timedelta
from pathlib import Path

from ag95 import GanttPlotDef, SinglePlot

if __package__:
    from ._page import DemoCase, DemoSection, render_demo_page
else:
    from _page import DemoCase, DemoSection, render_demo_page

_RUN_STATES = (('running', '#2ca02c'),
               ('stopped-user', '#6c757d'),
               ('stopped-error', '#d62728'))

_RUN_HOVER_TEMPLATE = (
    '<b>%{customdata[0]}</b> (%{fullData.name})<br>'
    'Start: %{customdata[1]}<br>'
    'End: %{customdata[2]}<br>'
    'Duration: %{customdata[3]}<br>'
    'Return code: %{customdata[4]}<br>'
    'Reason: %{customdata[5]}'
    '<extra></extra>'
)


def _sample_segments(start: datetime, bat: str):
    t0 = start + timedelta(minutes=20 * (0 if bat == 'bat-alpha' else 1))

    def lane(state):
        return f'{bat} - {state}' if bat != 'bat-solo' else state

    def custom(seg_start, seg_end, rc, reason):
        return [bat,
                seg_start.strftime('%Y-%m-%d %H:%M:%S'),
                seg_end.strftime('%Y-%m-%d %H:%M:%S'),
                f'{int((seg_end - seg_start).total_seconds() // 60)}m 0s',
                rc,
                reason]

    return [
        dict(lane=lane('running'),
             start=t0,
             end=t0 + timedelta(minutes=8),
             state='running',
             customdata=custom(t0, t0 + timedelta(minutes=8), '0', 'completed')),
        dict(lane=lane('stopped-user'),
             start=t0 + timedelta(minutes=8),
             end=t0 + timedelta(minutes=10),
             state='stopped-user',
             customdata=custom(t0 + timedelta(minutes=8), t0 + timedelta(minutes=10), '0', 'user_stop')),
        dict(lane=lane('stopped-error'),
             start=t0 + timedelta(minutes=10),
             end=t0 + timedelta(minutes=12),
             state='stopped-error',
             customdata=custom(t0 + timedelta(minutes=10), t0 + timedelta(minutes=12), '1', 'service_died')),
    ]


def _case(name: str, what_to_inspect: str | tuple[str, ...], plot: GanttPlotDef) -> DemoCase:
    return DemoCase(name=name,
                    what_to_inspect=what_to_inspect,
                    figure_html=SinglePlot(plot=plot).return_html_GanttPlot(show_fig=False,
                                                                           full_html=False))


def _cases() -> tuple[DemoCase, ...]:
    start = datetime(2026, 1, 1, 10, 0, 0)
    x_range = [start - timedelta(minutes=5), start + timedelta(minutes=120)]
    lanes = [f'{bat} - {state}' for bat in ('bat-alpha', 'bat-beta') for state, _ in _RUN_STATES]
    segments = _sample_segments(start, 'bat-alpha') + _sample_segments(start, 'bat-beta')
    single_segments = _sample_segments(start, 'bat-solo')

    fragment_plot = GanttPlotDef(lanes=lanes,
                                 segments=segments,
                                 state_colors=dict(_RUN_STATES),
                                 x_range=x_range,
                                 title='Gantt [fragment]')

    return (
        _case('multi-lane timeline with 3 states',
              ('Six lanes (bat-alpha and bat-beta, each with running / stopped-user / '
               'stopped-error) with green 8m, grey 2m and red 2m state segments.',
               'NOTE from the manual test: green/grey/red states with custom hoverdata '
               '(hover should show bat name, state, start, end, duration, return code, reason).'),
              GanttPlotDef(lanes=lanes,
                           segments=segments,
                           state_colors=dict(_RUN_STATES),
                           x_range=x_range,
                           title='Gantt [multi-lane timeline with 3 states]')),
        _case('single lane',
              ('One lane per state ("running", "stopped-user", "stopped-error") with '
               'the same 8m/2m/2m segments starting at 10:00.',
               'Hovered segments for "running" and "stopped-error" should use the custom '
               '_RUN_HOVER_TEMPLATE showing batch, start/end, duration, return code and reason.'),
              GanttPlotDef(lanes=[state for state, _ in _RUN_STATES],
                           segments=single_segments,
                           state_colors=dict(_RUN_STATES),
                           state_hovertemplates={'running': _RUN_HOVER_TEMPLATE,
                                                 'stopped-error': _RUN_HOVER_TEMPLATE},
                           x_range=x_range,
                           title='Gantt [single lane]')),
        _case('empty state',
              ('Same six lanes with segments=[], so no bars are drawn.',
               'NOTE from the manual test: a centered grey "No data" annotation should '
               'appear over a datetime x-axis.'),
              GanttPlotDef(lanes=lanes,
                           segments=[],
                           x_range=x_range,
                           title='Gantt [empty state]')),
        _case('fragment output',
              ('HTML-fragment check: the multi-lane timeline rendered with show_fig=False '
               'and full_html=False, embedded directly into this table cell.',
               'The graph must render inline without a nested <html> document; the console '
               'prints the fragment length and whether it contains <html>.'),
              fragment_plot),
        _case('axis titles',
              ('Multi-lane timeline with x_title="Time" and y_title="Batch / State".',
               'Both axis titles should appear alongside the datetime x ticks and lane names.'),
              GanttPlotDef(lanes=lanes,
                           segments=segments,
                           state_colors=dict(_RUN_STATES),
                           x_range=x_range,
                           title='Gantt [axis titles]',
                           x_title='Time',
                           y_title='Batch / State')),
    )


_SECTION = DemoSection(
    title='Single Gantt Plot – all cases',
    subtitle=[
        'One graph per row, with all cases visible at once.',
        'Compare each graph against the "What to inspect" column.',
    ],
    cases=_cases(),
)


def main(open_browser: bool = True) -> Path:
    start = datetime(2026, 1, 1, 10, 0, 0)
    x_range = [start - timedelta(minutes=5), start + timedelta(minutes=120)]
    lanes = [f'{bat} - {state}' for bat in ('bat-alpha', 'bat-beta') for state, _ in _RUN_STATES]
    html_fragment = SinglePlot(plot=GanttPlotDef(lanes=lanes,
                                                 segments=_sample_segments(start, 'bat-alpha')
                                                 + _sample_segments(start, 'bat-beta'),
                                                 state_colors=dict(_RUN_STATES),
                                                 x_range=x_range,
                                                 title='Gantt [fragment]')
                               ).return_html_GanttPlot(show_fig=False,
                                                       full_html=False)
    print(f'Fragment length: {len(html_fragment)} chars, contains <html>: {"<html>" in html_fragment.lower()}')
    return render_demo_page(page_title='Single Gantt Plot – review',
                            output_filename='SingleGanttPlot.html',
                            sections=[_SECTION],
                            open_browser=open_browser)


if __name__ == '__main__':
    main()
