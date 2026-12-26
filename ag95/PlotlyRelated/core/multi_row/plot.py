from typing import List
import plotly.graph_objects as go
from ..defs import (ScatterPlotDef,
                    BarPlotDef)
from .standard import _return_html_plot_without_hoversubplots
from .hoversubplots import _return_html_plot_with_hoversubplots

class MultiRowPlot:
    def __init__(self,
                 plots: List[ScatterPlotDef] | List[BarPlotDef],
                 title: str | bool = None,
                 height: int = None,
                 showlegend: bool = True):

        self.plots = plots
        self.title = title
        self.height = height
        self.showlegend = showlegend

    def _return_html_plot(self,
                          plot_type: type(go.Scatter) | type(go.Bar),
                          show_fig: bool = False,
                          include_plotlyjs: bool = False,
                          use_hoversubplots: bool = False,
                          full_html: bool = True):

        if use_hoversubplots:
            return self._return_html_plot_with_hoversubplots(plot_type=plot_type,
                                                             show_fig=show_fig,
                                                             include_plotlyjs=include_plotlyjs,
                                                             full_html=full_html)
        else:
            return self._return_html_plot_without_hoversubplots(plot_type=plot_type,
                                                                show_fig=show_fig,
                                                                include_plotlyjs=include_plotlyjs,
                                                                full_html=full_html)

    def _return_html_plot_without_hoversubplots(self,
                                                plot_type: type(go.Scatter) | type(go.Bar),
                                                show_fig: bool = False,
                                                include_plotlyjs: bool = False,
                                                full_html: bool = True):
        return _return_html_plot_without_hoversubplots(self,
                                                       plot_type=plot_type,
                                                       show_fig=show_fig,
                                                       include_plotlyjs=include_plotlyjs,
                                                       full_html=full_html)

    def _return_html_plot_with_hoversubplots(self,
                                             plot_type: type(go.Scatter) | type(go.Bar),
                                             show_fig: bool = False,
                                             include_plotlyjs: bool = False,
                                             full_html: bool = True):
        return _return_html_plot_with_hoversubplots(self,
                                                    plot_type=plot_type,
                                                    show_fig=show_fig,
                                                    include_plotlyjs=include_plotlyjs,
                                                    full_html=full_html)

    def return_html_ScatterPlot(self,
                                show_fig: bool = False,
                                include_plotlyjs: bool = False,
                                use_hoversubplots: bool = False,
                                full_html: bool = True):
        return self._return_html_plot(plot_type=go.Scatter,
                                      show_fig=show_fig,
                                      include_plotlyjs=include_plotlyjs,
                                      use_hoversubplots=use_hoversubplots,
                                      full_html=full_html)

    def return_html_BarPlot(self,
                            show_fig: bool = False,
                            include_plotlyjs: bool = False,
                            use_hoversubplots: bool = False,
                            full_html: bool = True):
        return self._return_html_plot(plot_type=go.Bar,
                                      show_fig=show_fig,
                                      include_plotlyjs=include_plotlyjs,
                                      use_hoversubplots=use_hoversubplots,
                                      full_html=full_html)
