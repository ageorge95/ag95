from datetime import (datetime,
                      timedelta)
import plotly.graph_objects as go

def _fmt_num(value):
    if value is None or value == 0:
        return ''
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if isinstance(value, int) or value.is_integer():
            return str(int(value))
        if abs(value) < 0.01:
            return f'{value:g}'
        return f'{value:.2f}'.rstrip('0').rstrip('.')
    return str(value)

def _trace_kwargs(plot,
                  plot_type,
                  i,
                  allow_horizontal: bool = True):
    horizontal = allow_horizontal and getattr(plot, 'horizontal', False)
    if horizontal:
        kwargs = {'y': plot.x_axis[i],
                  'x': plot.y_axis[i],
                  'orientation': 'h'}
    else:
        kwargs = {'x': plot.x_axis[i],
                  'y': plot.y_axis[i]}
    if plot.name:
        trace_name = plot.name[i]
        kwargs |= ({'name': trace_name})
        # Plotly drops 'name' from the default hoverinfo of single-trace
        # figures; keep it explicitly so named traces show their full name
        # on hover (hoverlabel_namelength=-1 prevents truncation).
        if trace_name and not getattr(plot, 'hovertemplate', None):
            kwargs |= ({'hoverinfo': 'all'})
    if plot.colors:
        if plot_type.__name__ == go.Scatter.__name__:
            kwargs |= ({'line': {'color': plot.colors[i]}})
        elif (plot_type.__name__ == go.Bar.__name__ or
              plot_type.__name__ == go.Histogram.__name__):
            kwargs |= ({'marker_color': plot.colors[i]})
    if hasattr(plot, 'forced_width'):
        if plot.forced_width:
            kwargs |= ({'width': plot.forced_width})
    if hasattr(plot, 'fill_method'):
        if plot.fill_method:
            kwargs |= ({'fill': plot.fill_method[i]})
    if plot_type.__name__ == go.Bar.__name__:
        if getattr(plot, 'base', None):
            kwargs |= ({'base': plot.base[i] if isinstance(plot.base, list) and
                        len(plot.base) > 0 and isinstance(plot.base[0], list) else plot.base})
        if getattr(plot, 'text', None):
            kwargs |= ({'text': plot.text[i],
                        'textposition': getattr(plot, 'textposition', 'auto')})
        customdata = getattr(plot, 'customdata', None)
        if customdata:
            kwargs |= ({'customdata': customdata[i]})
        hovertemplate = getattr(plot, 'hovertemplate', None)
        if hovertemplate:
            kwargs |= ({'hovertemplate': hovertemplate if isinstance(hovertemplate, str)
                        else hovertemplate[i]})
    if plot_type.__name__ == go.Scatter.__name__:
        mode = getattr(plot, 'mode', None)
        trace_mode = mode if isinstance(mode, str) else (mode[i] if mode else 'lines')
        if trace_mode == 'lines' and len(plot.x_axis[i]) < 2:
            trace_mode = 'lines+markers'
        kwargs |= ({'mode': trace_mode})
    return kwargs

def _apply_bar_layout(fig, plot):
    if getattr(plot, 'barmode', None):
        fig.update_layout(barmode=plot.barmode)
    if getattr(plot, 'bargap', None) is not None:
        fig.update_layout(bargap=plot.bargap)

def _apply_shared_layout(fig,
                         plot,
                         default_hovermode: str = 'x',
                         hovermode_override: str = None,
                         empty_text_override: str = None):
    layout = {}
    height = getattr(plot, 'height', None)
    if height is not None:
        layout['height'] = height
    layout['hovermode'] = hovermode_override or getattr(plot, 'hovermode', None) or default_hovermode
    showlegend = getattr(plot, 'showlegend', None)
    names = getattr(plot, 'name', None)
    if isinstance(names, str):
        names = [names]
    if showlegend is not None:
        layout['showlegend'] = showlegend
    elif names and any(names):
        # Plotly hides the legend for single-trace figures by default
        layout['showlegend'] = True
    y_title = getattr(plot, 'y_title', None)
    if y_title:
        layout['yaxis_title'] = y_title
    x_title = getattr(plot, 'x_title', None)
    if x_title:
        layout['xaxis_title'] = x_title
    fig.update_layout(**layout)

    # Keep the small explicit margins as the minimum and let Plotly grow them
    # only when tick labels / axis titles need more room.
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)

    x_range = getattr(plot, 'x_range', None)
    if x_range:
        if isinstance(x_range[0], datetime):
            fig.update_xaxes(type='date')
        fig.update_xaxes(range=x_range)

    empty_text = getattr(plot, 'empty_text', None) or empty_text_override
    if empty_text:
        if not x_range:
            fig.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)
            fig.update_yaxes(showticklabels=False, showgrid=False, zeroline=False)
        else:
            fig.update_yaxes(range=[0, 1])
        fig.add_annotation(text=empty_text,
                           xref='paper', yref='paper', x=0.5, y=0.5,
                           showarrow=False,
                           font=dict(size=14, color='grey'))

def _full_number_format():
    return {'tickformat': ',.6~f',  # Fixed point format with up to 6 decimal places, remove trailing zeros
            'exponentformat': 'none',  # Disable scientific notation
            'hoverformat': ',.6~f'}  # Same format for hover labels

def _is_numeric_x_axis(plot):
    if len(plot.x_axis) > 0 and len(plot.x_axis[0]) > 0:
        first_value = plot.x_axis[0][0]
        return isinstance(first_value, (int, float)) and not isinstance(first_value, bool)
    return False

def _datetime_range_and_grey(plot):
    force = plot.force_show_until_current_datetime
    grey = plot.grey_out_missing_data_until_current_datetime
    if not (force or grey):
        return None, None
    oldest_datapoint_refined = min([min(_) for _ in plot.x_axis]) - timedelta(seconds=5)
    newest_datapoint_refined = max([max(_) for _ in plot.x_axis]) + timedelta(seconds=5)
    newest_datapoint = max([max(_) for _ in plot.x_axis])

    # force show up until the current datetime, or limit the plot horizontally
    # to see the missing data until the current time
    xaxis_range = [oldest_datapoint_refined, plot.now] if force else [oldest_datapoint_refined, newest_datapoint_refined]

    # mark the missing data up until the current datetime with grey
    grey_vrect = ({'x0': newest_datapoint,
                   'x1': plot.now,
                   'fillcolor': 'grey',
                   'opacity': 0.5} if grey else None)
    return xaxis_range, grey_vrect
