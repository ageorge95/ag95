"""Manual-review page for SinglePlot.return_html_HistogramPlot."""

from datetime import datetime, timedelta
from pathlib import Path

from ag95 import HistogramPlotDef, SinglePlot

if __package__:
    from ._page import DemoCase, DemoSection, render_demo_page
else:
    from _page import DemoCase, DemoSection, render_demo_page


def _case(name: str, what_to_inspect: str | tuple[str, ...], plot: HistogramPlotDef) -> DemoCase:
    return DemoCase(name=name,
                    what_to_inspect=what_to_inspect,
                    figure_html=SinglePlot(plot=plot).return_html_HistogramPlot(show_fig=False,
                                                                               full_html=False))


_CASES = (
    _case('single_line',
          ('One unnamed histogram built from x=[1,2,3,4,5] (and y=[2,2,2,3,4] '
           'passed through the shared definition).',
           'No legend entry should appear because no name was given.'),
          HistogramPlotDef(x_axis=[[1, 2, 3, 4, 5]],
                           y_axis=[[2, 2, 2, 3, 4]])),
    _case('single_line & name',
          ('Same histogram, now labelled "my_plot_line_1" in the legend.',
           'Hover should show the full trace name (not truncated).'),
          HistogramPlotDef(x_axis=[[1, 2, 3, 4, 5]],
                           y_axis=[[2, 2, 2, 3, 4]],
                           name=['my_plot_line_1'])),
    _case('double_line & name',
          ('Two overlaid named histograms: "my_plot_line_1" and "my_plot_line_2".',
           'Both legend entries should be visible and hovering should show both counts.'),
          HistogramPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                   [1, 2, 3, 4, 5]],
                           y_axis=[[2, 2, 2, 3, 4],
                                   [3, 3, 3, 4, 5]],
                           name=['my_plot_line_1',
                                 'my_plot_line_2'])),
    _case('double_line & name & forced red color',
          ('Both histogram series are red (colors=["red", "red"] overrides the default palette).',
           'Both legend names remain visible.'),
          HistogramPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                   [1, 2, 3, 4, 5]],
                           y_axis=[[2, 2, 2, 3, 4],
                                   [3, 3, 3, 4, 5]],
                           colors=['red', 'red'],
                           name=['my_plot_line_1',
                                 'my_plot_line_2'])),
    _case('double_line & name & forced_y_limits',
          ('Y axis forced to [-10, 20], giving extra headroom and negative space below 0.',
           'Check the y-axis tick labels span -10 to 20.'),
          HistogramPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                   [1, 2, 3, 4, 5]],
                           y_axis=[[2, 2, 2, 3, 4],
                                   [3, 3, 3, 4, 5]],
                           name=['my_plot_line_1',
                                 'my_plot_line_2'],
                           forced_y_limits=[-10, 20])),
    _case('double_line & name & vrects',
          ('Two vertical highlighted bands: translucent green over x=3..4 (opacity 0.2) '
           'and strong red over x=4..5 (opacity 0.8).',
           'Bands should sit behind the histogram bars and cover the full plot height.'),
          HistogramPlotDef(x_axis=[[1, 2, 3, 4, 5],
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
           'Bands should sit behind the histogram bars and cover the full plot width.'),
          HistogramPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                   [1, 2, 3, 4, 5]],
                           y_axis=[[2, 2, 2, 3, 4],
                                   [3, 3, 3, 4, 5]],
                           name=['my_plot_line_1',
                                 'my_plot_line_2'],
                           h_rects=[{'y0': 3, 'y1': 4, 'fillcolor': 'green', 'opacity': 0.2},
                                    {'y0': 4, 'y1': 5, 'fillcolor': 'red', 'opacity': 0.8}])),
    _case('double_line & name (datetime x-axis)',
          ('X axis shows timestamps from 10 to 7 minutes ago with date/time tick labels.',
           'Both named histogram series should still render.'),
          HistogramPlotDef(x_axis=[[datetime.now() - timedelta(minutes=10),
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
          ('X axis is extended up to the current time (right edge = now), leaving '
           'empty space after the last datapoint.',
           'Date/time ticks should be visible across the extended range.'),
          HistogramPlotDef(x_axis=[[datetime.now() - timedelta(minutes=10),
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
           'Grey band highlights missing data; both named histogram series remain visible.'),
          HistogramPlotDef(x_axis=[[datetime.now() - timedelta(minutes=10),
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
          HistogramPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                   [1, 2, 3, 4, 5]],
                           y_axis=[[2, 2, 2, 3, 4],
                                   [3, 3, 3, 4, 5]],
                           name=['my_plot_line_1',
                                 'my_plot_line_2'],
                           x_annotations=[[3.5, 'Threshold X'],
                                          [4.5, 'Threshold Y']])),
    _case('double_line & name & axis titles',
          ('Two named histograms with x_title="Value" and y_title="Count".',
           'Both axis titles should appear alongside the tick labels without clipping.'),
          HistogramPlotDef(x_axis=[[1, 2, 3, 4, 5],
                                   [1, 2, 3, 4, 5]],
                           y_axis=[[2, 2, 2, 3, 4],
                                   [3, 3, 3, 4, 5]],
                           name=['my_plot_line_1',
                                 'my_plot_line_2'],
                           x_title='Value',
                           y_title='Count')),
)

_SECTION = DemoSection(
    title='Single Histogram Plot – all cases',
    subtitle=[
        'One graph per row, with all cases visible at once.',
        'Compare each graph against the "What to inspect" column.',
    ],
    cases=_CASES,
)


def main(open_browser: bool = True) -> Path:
    return render_demo_page(page_title='Single Histogram Plot – review',
                            output_filename='SingleHistogramPlot.html',
                            sections=[_SECTION],
                            open_browser=open_browser)


if __name__ == '__main__':
    main()
