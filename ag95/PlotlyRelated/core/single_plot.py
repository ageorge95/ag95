from datetime import timedelta
import plotly.graph_objects as go
from .common import (_apply_bar_layout,
                     _apply_shared_layout,
                     _datetime_range_and_grey,
                     _fmt_num,
                     _full_number_format,
                     _is_numeric_x_axis,
                     _trace_kwargs)
from .defs import (ScatterPlotDef,
                   BarPlotDef,
                   HistogramPlotDef,
                   CategoryBarPlotDef,
                   GanttPlotDef)

class SinglePlot:
    def __init__(self,
                 plot: ScatterPlotDef | BarPlotDef | HistogramPlotDef | CategoryBarPlotDef | GanttPlotDef):

        self.plot = plot

    def _return_html_from_figure(self,
                                 fig: go.Figure,
                                 default_hovermode: str = 'x',
                                 show_fig: bool = False,
                                 include_plotlyjs: bool = False,
                                 full_html: bool = True,
                                 hovermode_override: str = None,
                                 empty_text_override: str = None):
        fig.update_layout(margin=dict(l=25, r=25, t=50, b=25),
                          hoverlabel_namelength=-1)
        _apply_shared_layout(fig,
                             self.plot,
                             default_hovermode=default_hovermode,
                             hovermode_override=hovermode_override,
                             empty_text_override=empty_text_override)
        if show_fig:
            fig.show()
        return fig.to_html(include_plotlyjs=include_plotlyjs,
                           full_html=full_html)

    def _return_html_plot(self,
                          plot_type: type(go.Scatter) | type(go.Bar) | type(go.Histogram),
                          show_fig: bool = False,
                          include_plotlyjs: bool = False,
                          full_html: bool = True):
        data = []
        for i in range(len(self.plot.x_axis)):
            data.append(plot_type(**_trace_kwargs(self.plot, plot_type, i)))

        fig = go.Figure(data=data,
                        layout={'title_text': self.plot.title})

        # add any eventual vertical or horizontal rectangles
        if self.plot.v_rects:
            for _ in self.plot.v_rects:
                fig.add_vrect(**_)
        if self.plot.h_rects:
            for _ in self.plot.h_rects:
                fig.add_hrect(**_)

        update_args = {}

        # fully show the trace name by default
        update_args |= {'hoverlabel_namelength': -1}

        # Check if full number format is requested
        if hasattr(self.plot, 'use_full_number_format') and self.plot.use_full_number_format:
            # Use a smarter format that handles both large numbers and decimal places
            update_args |= {'yaxis': _full_number_format()}

            # Set number formatting for x-axis only if it's numeric (not datetime)
            if _is_numeric_x_axis(self.plot):
                update_args |= {'xaxis': _full_number_format()}

        xaxis_range, grey_vrect = _datetime_range_and_grey(self.plot)
        if xaxis_range is not None:
            update_args |= {'xaxis_range': xaxis_range}
        if grey_vrect is not None:
            fig.add_vrect(**grey_vrect)

        if self.plot.forced_y_limits:
            # force show only a certain y axis portion
            update_args |= {'yaxis_range': [self.plot.forced_y_limits[0], self.plot.forced_y_limits[1]]}

        # remove the excessive white margins
        update_args |= {'margin': dict(l=25, r=25, t=50, b=25)}

        # update data on hover by default
        update_args |= {'hovermode': 'x'}

        fig.update_layout(**update_args)

        _apply_shared_layout(fig, self.plot, default_hovermode='x')
        if plot_type.__name__ == go.Bar.__name__:
            _apply_bar_layout(fig, self.plot)
            if getattr(self.plot, 'reverse_categories', False):
                fig.update_yaxes(autorange='reversed')

        if hasattr(self.plot, 'x_annotations') and self.plot.x_annotations:
                for prediction in self.plot.x_annotations:
                    # add dashed lines
                    fig.add_shape(
                        type="line",
                        x0=prediction[0],
                        x1=prediction[0],
                        y0=0,
                        y1=1,
                        xref="x",
                        yref="paper",
                        layer="above",
                        line=dict(
                            color="Red",
                            width=2,
                            dash="dash",
                        )
                    )

                    # add text annotation
                    fig.add_annotation(
                        x=prediction[0],
                        y=1,    # Place exactly on top of the plot area
                        xref="x",
                        yref="paper",
                        text=f"{prediction[1]}",
                        showarrow=False,
                        yanchor="bottom", # Sit on top of the y position
                        font=dict(
                            color="Red",
                            size=12
                        )
                    )

        return self._return_html_from_figure(fig,
                                             default_hovermode='x',
                                             show_fig=show_fig,
                                             include_plotlyjs=include_plotlyjs,
                                             full_html=full_html)

    def return_html_ScatterPlot(self,
                                show_fig: bool = False,
                                include_plotlyjs: bool = False,
                                full_html: bool = True):
        return self._return_html_plot(plot_type=go.Scatter,
                                      show_fig=show_fig,
                                      include_plotlyjs=include_plotlyjs,
                                      full_html=full_html)

    def return_html_BarPlot(self,
                            show_fig: bool = False,
                            include_plotlyjs: bool = False,
                            full_html: bool = True):
        return self._return_html_plot(plot_type=go.Bar,
                                      show_fig=show_fig,
                                      include_plotlyjs=include_plotlyjs,
                                      full_html=full_html)

    def return_html_HistogramPlot(self,
                                  show_fig: bool = False,
                                  include_plotlyjs: bool = False,
                                  full_html: bool = True):
        return self._return_html_plot(plot_type=go.Histogram,
                                      show_fig=show_fig,
                                      include_plotlyjs=include_plotlyjs,
                                      full_html=full_html)

    def return_html_CategoryBarPlot(self,
                                    show_fig: bool = False,
                                    include_plotlyjs: bool = False,
                                    full_html: bool = True):
        plot = self.plot
        categories = plot.categories
        has_data = bool(categories) and any(
            any(v is not None and v != 0 for v in series) for series in plot.values
        )
        fig = go.Figure(layout={'title_text': plot.title})
        if plot.y_title:
            fig.update_layout(yaxis_title=plot.y_title)
        if plot.x_title:
            fig.update_layout(xaxis_title=plot.x_title)
        if not has_data:
            return self._return_html_from_figure(fig,
                                                 default_hovermode='closest',
                                                 show_fig=show_fig,
                                                 include_plotlyjs=include_plotlyjs,
                                                 full_html=full_html,
                                                 hovermode_override='closest',
                                                 empty_text_override='No data')

        traces = []
        for idx, series in enumerate(plot.values):
            kwargs = {'name': plot.names[idx] if plot.names and idx < len(plot.names) else None}
            if plot.colors and idx < len(plot.colors):
                kwargs['marker_color'] = plot.colors[idx]
            if plot.show_values:
                kwargs['text'] = [_fmt_num(v) for v in series]
                kwargs['textposition'] = 'auto'
            if plot.horizontal:
                traces.append(go.Bar(y=categories, x=series, orientation='h', **kwargs))
            else:
                traces.append(go.Bar(x=categories, y=series, **kwargs))
        fig.add_traces(traces)
        fig.update_layout(barmode=plot.barmode)
        if plot.horizontal:
            fig.update_yaxes(autorange='reversed')

        return self._return_html_from_figure(fig,
                                             default_hovermode=plot.hovermode,
                                             show_fig=show_fig,
                                             include_plotlyjs=include_plotlyjs,
                                             full_html=full_html)

    def return_html_GanttPlot(self,
                              show_fig: bool = False,
                              include_plotlyjs: bool = False,
                              full_html: bool = True):
        plot = self.plot
        fig = go.Figure(layout={'title_text': plot.title})
        by_state = {}
        for seg in plot.segments:
            if seg['end'] < seg['start']:
                continue
            by_state.setdefault(seg['state'], []).append(seg)

        if not by_state:
            return self._return_html_from_figure(fig,
                                                 default_hovermode='closest',
                                                 show_fig=show_fig,
                                                 include_plotlyjs=include_plotlyjs,
                                                 full_html=full_html,
                                                 hovermode_override='closest',
                                                 empty_text_override='No data')

        traces = []
        for state, state_segments in by_state.items():
            ys, bases, widths, custom = [], [], [], []
            for seg in state_segments:
                ys.append(seg['lane'])
                bases.append(seg['start'])
                delta = seg['end'] - seg['start']
                width_ms = delta.total_seconds() * 1000.0 if isinstance(delta, timedelta) else float(delta) * 1000.0
                widths.append(max(width_ms, 1000.0))
                custom.append(seg.get('customdata'))
            kwargs = {'name': state,
                      'y': ys,
                      'x': widths,
                      'base': bases,
                      'orientation': 'h'}
            color = (plot.state_colors or {}).get(state)
            if color is None:
                color = next((s.get('color') for s in state_segments if s.get('color')), None)
            if color:
                kwargs['marker_color'] = color
            if any(_ is not None for _ in custom):
                kwargs['customdata'] = custom
            hover_template = next((s['hover_template'] for s in state_segments if s.get('hover_template')), None)
            if hover_template is None and plot.state_hovertemplates:
                hover_template = plot.state_hovertemplates.get(state)
            if hover_template:
                kwargs['hovertemplate'] = hover_template
            traces.append(go.Bar(**kwargs))

        fig.add_traces(traces)
        fig.update_layout(barmode='overlay')
        fig.update_yaxes(categoryorder='array',
                         categoryarray=list(reversed(plot.lanes)),
                         range=[-0.5, len(plot.lanes) - 0.5])
        return self._return_html_from_figure(fig,
                                             default_hovermode=plot.hovermode,
                                             show_fig=show_fig,
                                             include_plotlyjs=include_plotlyjs,
                                             full_html=full_html)
