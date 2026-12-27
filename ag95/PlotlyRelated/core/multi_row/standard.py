import plotly.graph_objects as go
from plotly.subplots import make_subplots
from ..common import (_apply_bar_layout,
                      _full_number_format,
                      _is_numeric_x_axis,
                      _trace_kwargs)
from .shared import (_add_rects,
                     _add_x_annotations,
                     _apply_datetime_constraints,
                     _bottom_x_title)

def _return_html_plot_without_hoversubplots(self,
                                            plot_type: type(go.Scatter) | type(go.Bar),
                                            show_fig: bool = False,
                                            include_plotlyjs: bool = False,
                                            full_html: bool = True):

    fig = make_subplots(rows=len(self.plots),
                        cols=1,
                        shared_xaxes=True,
                        subplot_titles=[_.title for _ in self.plots],
                        vertical_spacing = (1/len(self.plots)) * 0.25)

    for row_id, plot in enumerate(self.plots, 1):
        traces = []
        for i in range(len(plot.x_axis)):
            traces.append(plot_type(**_trace_kwargs(plot, plot_type, i,
                                                    allow_horizontal=False)))

        fig.add_traces(traces,
                       rows=row_id,
                       cols=1)

        _add_rects(fig,
                   plot,
                   row_id,
                   {'row': row_id, 'col': 1})

        _add_x_annotations(fig,
                           plot,
                           row_id,
                           shape_extra_kwargs={'row': row_id, 'col': 1})

        if plot.forced_y_limits:
            fig.update_yaxes(range=[plot.forced_y_limits[0], plot.forced_y_limits[1]],
                             row=row_id,
                             col=1)

        if hasattr(plot, 'use_full_number_format') and plot.use_full_number_format:
            # Update y-axis formatting for this subplot
            fig.update_yaxes(**_full_number_format(),
                             row=row_id,
                             col=1)

            # Update x-axis formatting only if it's numeric (not datetime)
            if _is_numeric_x_axis(plot):
                fig.update_xaxes(**_full_number_format(),
                                 row=row_id,
                                 col=1)

        _apply_datetime_constraints(fig,
                                    plot,
                                    row_id,
                                    {'row': row_id, 'col': 1})

        y_title = getattr(plot, 'y_title', '')
        if y_title:
            fig.update_yaxes(title_text=y_title,
                             row=row_id,
                             col=1)

    bottom_x_title = _bottom_x_title(self.plots)
    if bottom_x_title:
        fig.update_xaxes(title_text=bottom_x_title,
                         row=len(self.plots),
                         col=1)

    update_args = {'title_text': self.title,
                   'showlegend': self.showlegend}

    # update the height if requested
    if self.height:
        update_args |= {'height': self.height}

    # force the tick labels by default
    update_args |= {'xaxis_showticklabels': True}

    # update data on hover by default
    update_args |= {'hovermode': 'x'}

    # remove the excessive white margins, leaving room for axis titles when present
    has_y_title = any(getattr(plot, 'y_title', '') for plot in self.plots)
    update_args |= {'margin': dict(l=60 if has_y_title else 0,
                                   r=0,
                                   t=50,
                                   b=50 if bottom_x_title else 25)}

    # fully show the trace name by default
    update_args |= {'hoverlabel_namelength': -1}

    # force show the x axis to show on all subplots
    # xaxis{n}_showticklabels is needed for each axis in order to show the x axis, when the shared_axes is ON
    if len(self.plots) > 1:
        force_show_x_axis_args = dict([[f'xaxis{i}_showticklabels', True] for i, _ in enumerate(range(2,len(self.plots)+1),1)])
        update_args |= force_show_x_axis_args

    fig.update_layout(**update_args)
    for plot in self.plots:
        _apply_bar_layout(fig, plot)

    if show_fig:
        fig.show()

    return fig.to_html(include_plotlyjs=include_plotlyjs,
                       full_html=full_html)
