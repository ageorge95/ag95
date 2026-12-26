from datetime import datetime,\
    timedelta
from ag95 import GanttPlotDef,\
    SinglePlot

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

def suite_of_tests():
    start = datetime(2026, 1, 1, 10, 0, 0)
    x_range = [start - timedelta(minutes=5), start + timedelta(minutes=120)]

    # TEST SingleGanttPlot [multi-lane timeline with 3 states]
    lanes = [f'{bat} - {state}' for bat in ('bat-alpha', 'bat-beta') for state, _ in _RUN_STATES]
    segments = _sample_segments(start, 'bat-alpha') + _sample_segments(start, 'bat-beta')
    SinglePlot(plot=GanttPlotDef(lanes=lanes,
                                 segments=segments,
                                 state_colors=dict(_RUN_STATES),
                                 x_range=x_range,
                                 title='Gantt [multi-lane timeline with 3 states]')).return_html_GanttPlot(show_fig=True)
    input('You should see SingleGanttPlot [multi-lane timeline with 3 states];'
          ' NOTE: green/grey/red states with custom hoverdata.'
          ' press any key to continue, if the manual test is passed.')

    # TEST SingleGanttPlot [single lane]
    single_segments = _sample_segments(start, 'bat-solo')
    SinglePlot(plot=GanttPlotDef(lanes=[state for state, _ in _RUN_STATES],
                                 segments=single_segments,
                                 state_colors=dict(_RUN_STATES),
                                 state_hovertemplates={'running': _RUN_HOVER_TEMPLATE,
                                                       'stopped-error': _RUN_HOVER_TEMPLATE},
                                 x_range=x_range,
                                 title='Gantt [single lane]')).return_html_GanttPlot(show_fig=True)
    input('You should see SingleGanttPlot [single lane];'
          ' press any key to continue, if the manual test is passed.')

    # TEST SingleGanttPlot [empty state]
    SinglePlot(plot=GanttPlotDef(lanes=lanes,
                                 segments=[],
                                 x_range=x_range,
                                 title='Gantt [empty state]')).return_html_GanttPlot(show_fig=True)
    input('You should see SingleGanttPlot [empty state];'
          ' NOTE: centered grey "No data" annotation over a datetime x-axis.'
          ' press any key to continue, if the manual test is passed.')

    # TEST SingleGanttPlot [fragment output]
    html_fragment = SinglePlot(plot=GanttPlotDef(lanes=lanes,
                                                 segments=segments,
                                                 state_colors=dict(_RUN_STATES),
                                                 x_range=x_range,
                                                 title='Gantt [fragment]')).return_html_GanttPlot(show_fig=False,
                                                                                                  full_html=False)
    print(f'Fragment length: {len(html_fragment)} chars, contains <html>: {"<html>" in html_fragment.lower()}')


if __name__ == '__main__':
    print('No automatic tests implemented so far; Please check the expected behavior manually.')

    suite_of_tests()

    print('All tests are PASSED !')
