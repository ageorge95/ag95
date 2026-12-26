"""Manual-review page for SinglePlot.return_html_ScatterPlot."""

from datetime import datetime, timedelta
from pathlib import Path

from ag95 import ScatterPlotDef, SinglePlot

if __package__:
    from ._page import DemoCase, DemoSection, render_demo_page
else:
    from _page import DemoCase, DemoSection, render_demo_page


def _case(name: str, what_to_inspect: str | tuple[str, ...], plot: ScatterPlotDef) -> DemoCase:
    return DemoCase(name=name,
                    what_to_inspect=what_to_inspect,
                    figure_html=SinglePlot(plot=plot).return_html_ScatterPlot(show_fig=False,
                                                                             full_html=False))


_CASES = (
    _case('single_line',
          ('One unnamed blue line through (1,2), (2,2), (3,2), (4,3), (5,4).',
           'No legend entry should appear because no name was given.'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4]])),
    _case('single_line & name',
          ('Same single line, now labelled "my_plot_line_1" in the legend.',
           'Hover should show the full trace name (not truncated).'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4]],
                         name=['my_plot_line_1'])),
    _case('double_line & name',
          ('Two distinct lines with legend entries "my_plot_line_1" (2,2,2,3,4) '
           'and "my_plot_line_2" (3,3,3,4,5).',
           'Hovering an x value should display values for both lines.'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                 [1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         name=['my_plot_line_1',
                               'my_plot_line_2'])),
    _case('double_line & name & forced red color',
          ('Both lines must be red (colors=["red", "red"] overrides the default palette).',
           'Legend still shows both distinct names.'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                 [1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         colors=['red', 'red'],
                         name=['my_plot_line_1',
                               'my_plot_line_2'])),
    _case('double_line & name & fill',
          ('Area between the two lines is filled (fill_method="tonexty" on the second line).',
           'Both lines and their legend entries remain visible.'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                 [1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         fill_method=['tonexty',
                                      'tonexty'],
                         name=['my_plot_line_1',
                               'my_plot_line_2'])),
    _case('double_line & name & forced_y_limits',
          ('Y axis is forced to [-10, 20], so both lines occupy a small band near the middle.',
           'Check that the y-axis tick labels span -10 to 20.'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                 [1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         name=['my_plot_line_1',
                               'my_plot_line_2'],
                         forced_y_limits=[-10, 20])),
    _case('double_line & name & vrects',
          ('Two vertical highlighted bands: translucent green over x=3..4 (opacity 0.2) '
           'and strong red over x=4..5 (opacity 0.8).',
           'Bands should sit behind both lines and cover the full plot height.'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                 [1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         name=['my_plot_line_1',
                               'my_plot_line_2'],
                         v_rects=[{'x0': 3, 'x1': 4, 'fillcolor': 'green', 'opacity': 0.2},
                                  {'x0': 4, 'x1': 5, 'fillcolor': 'red', 'opacity': 0.8}])),
    _case('double_line & name & hrects',
          ('Two horizontal highlighted bands: translucent green over y=3..4 (opacity 0.2) '
           'and strong red over y=4..5 (opacity 0.8).',
           'Bands should sit behind both lines and cover the full plot width.'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                 [1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         name=['my_plot_line_1',
                               'my_plot_line_2'],
                         h_rects=[{'y0': 3, 'y1': 4, 'fillcolor': 'green', 'opacity': 0.2},
                                  {'y0': 4, 'y1': 5, 'fillcolor': 'red', 'opacity': 0.8}])),
    _case('double_line & name (datetime x-axis)',
          ('X axis shows timestamps from 10 to 7 minutes ago with date/time tick labels '
           'instead of plain numbers.',
           'Both named lines should still render with 5 and 4 y-values respectively.'),
          ScatterPlotDef(x_axis=[[datetime.now() - timedelta(minutes=10),
                                  datetime.now() - timedelta(minutes=9),
                                  datetime.now() - timedelta(minutes=8),
                                  datetime.now() - timedelta(minutes=7)],
                                 [datetime.now() - timedelta(minutes=10),
                                  datetime.now() - timedelta(minutes=9),
                                  datetime.now() - timedelta(minutes=8),
                                  datetime.now() - timedelta(minutes=7)]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         name=['my_plot_line_1',
                               'my_plot_line_2'])),
    _case('double_line & name & force_show_until_current_datetime',
          ('X axis is extended up to the current time (right edge = now), leaving empty '
           'space after the last datapoint.',
           'Date/time ticks should be visible across the extended range.'),
          ScatterPlotDef(x_axis=[[datetime.now() - timedelta(minutes=10),
                                  datetime.now() - timedelta(minutes=9),
                                  datetime.now() - timedelta(minutes=8),
                                  datetime.now() - timedelta(minutes=7)],
                                 [datetime.now() - timedelta(minutes=10),
                                  datetime.now() - timedelta(minutes=9),
                                  datetime.now() - timedelta(minutes=8),
                                  datetime.now() - timedelta(minutes=7)]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         name=['my_plot_line_1',
                               'my_plot_line_2'],
                         force_show_until_current_datetime=True)),
    _case('double_line & name & force_show_until_current_datetime & grey_out_missing_data_until_current_datetime',
          ('Same now-extended x axis plus a semi-transparent grey vertical band covering '
           'the gap from the newest datapoint to the current time.',
           'Grey band highlights missing data; both named lines remain visible.'),
          ScatterPlotDef(x_axis=[[datetime.now() - timedelta(minutes=10),
                                  datetime.now() - timedelta(minutes=9),
                                  datetime.now() - timedelta(minutes=8),
                                  datetime.now() - timedelta(minutes=7)],
                                 [datetime.now() - timedelta(minutes=10),
                                  datetime.now() - timedelta(minutes=9),
                                  datetime.now() - timedelta(minutes=8),
                                  datetime.now() - timedelta(minutes=7)]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         name=['my_plot_line_1',
                               'my_plot_line_2'],
                         force_show_until_current_datetime=True,
                         grey_out_missing_data_until_current_datetime=True)),
    _case('double_line & name & x_annotations',
          ('Red dashed vertical lines at x=3.5 ("Threshold X") and x=4.5 ("Threshold Y").',
           'NOTE from the manual test: annotation text should be at the TOP of the plot.'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                 [1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         name=['my_plot_line_1',
                               'my_plot_line_2'],
                         x_annotations=[[3.5, 'Threshold X'],
                                        [4.5, 'Threshold Y']])),
    _case('markers',
          ('First trace uses markers only (no connecting line); second trace uses '
           'lines+markers, so marker dots appear on both lines.',
           'Both legend names and hover values should still match the data.'),
          ScatterPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                 [1, 2, 3, 4, 5]],
                         y_axis=[[2, 2, 2, 3, 4],
                                 [3, 3, 3, 4, 5]],
                         name=['my_plot_line_1',
                               'my_plot_line_2'],
                         mode=['markers', 'lines+markers'])),
    _case('single point with lines mode auto-upgraded',
          ('One marker at (3, 7) named "single_point".',
           'NOTE from the manual test: a single point requested with mode="lines" must '
           'be auto-upgraded so the point is visible as a marker.'),
          ScatterPlotDef(x_axis=[[3]],
                         y_axis=[[7]],
                         name=['single_point'],
                         mode='lines')),
)

_SECTION = DemoSection(
    title='Single Scatter Plot – all cases',
    subtitle=[
        'One graph per row, with all cases visible at once.',
        'Compare each graph against the "What to inspect" column.',
    ],
    cases=_CASES,
)


def main(open_browser: bool = True) -> Path:
    return render_demo_page(page_title='Single Scatter Plot – review',
                            output_filename='SingleScatterPlot.html',
                            sections=[_SECTION],
                            open_browser=open_browser)


if __name__ == '__main__':
    main()
