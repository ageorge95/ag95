import plotly.graph_objects as go
from ..common import (_apply_bar_layout,
                      _full_number_format,
                      _is_numeric_x_axis,
                      _trace_kwargs)
from .shared import (_add_rects,
                     _add_x_annotations,
                     _apply_datetime_constraints,
                     _bottom_x_title)

def _return_html_plot_with_hoversubplots(self,
                                         plot_type: type(go.Scatter) | type(go.Bar),
                                         show_fig: bool = False,
                                         include_plotlyjs: bool = False,
                                         full_html: bool = True):
    # NOTE for future self: make_subplots() would have worked better in this case
    # BUT as of Apr25 the hoversubplots feature only works via the go.Figure() plot creation method

    # #############################################
    # ########## Initial layout configuration #####
    # #############################################
    total_plots = len(self.plots)

    # Use the same vertical spacing calculation as in make_subplots
    vertical_spacing = (1 / total_plots) * 0.25
    plot_height = (1 - (total_plots - 1) * vertical_spacing) / total_plots

    # Build domains from bottom to top
    domains = []
    for i in range(total_plots):
        bottom = i * (plot_height + vertical_spacing)
        top = bottom + plot_height
        domains.append([bottom, top])

    # Reverse so first subplot is at the top
    domains = domains[::-1]

    # initial plot layout
    layout = dict(
        hoversubplots="axis", # enable parallel cursor hovering over all the subplots
        hoverlabel_namelength=-1, # fully show the trace name by default
        title=dict(text=self.title), # the title of the plot (NOT of the subplots but of the larger plot)
        hovermode="x", # update data on hover by default
    )

    bottom_x_title = _bottom_x_title(self.plots)

    # Set domains for each y-axis
    for row_id in range(1, total_plots + 1):
        yaxis_name = f'yaxis{row_id}' if row_id > 1 else 'yaxis'
        yaxis_layout = dict(
            domain=domains[row_id - 1],
            showticklabels=True
        )
        y_title = getattr(self.plots[row_id - 1], 'y_title', '')
        if y_title:
            yaxis_layout['title'] = dict(text=y_title)
        layout[yaxis_name] = yaxis_layout

        # Shared Data Axis Logic:
        # The Main Axis 'xaxis' is used for ALL data traces to ensure perfect hover synchronization.
        # We anchor it to the BOTTOM-MOST plot (row_id = total_plots) so it behaves normally for that plot.
        # For all other UPPER plots, we create "Phantom Axes" just for visual ticks.

        # Bottom Plot (Row N) -> Uses the Main Axis 'xaxis'
        if row_id == total_plots:
             xaxis_layout = dict(
                anchor=yaxis_name.replace('axis', ''), # anchor to yN
                showticklabels=True,
                side='bottom'
             )
             if bottom_x_title:
                 xaxis_layout['title'] = dict(text=bottom_x_title)
             layout['xaxis'] = xaxis_layout
        else:
             # Upper Plots -> Use Phantom Axes (xaxis2, xaxis3...) just for visuals
             # We use sequential IDs based on row (row 1 -> xaxis2, row 2 -> xaxis3... to avoid collision with main 'xaxis')
             # ACTUALLY, simpler naming:
             # Main is xaxis.
             # Let's use xaxis_name = xaxis2, xaxis3...
             phantom_xaxis_name = f'xaxis{row_id + 1}'

             layout[phantom_xaxis_name] = dict(
                anchor=yaxis_name.replace('axis', ''), # anchor to y, y2...
                showticklabels=True,
                matches='x', # link range/zoom to main axis
                side='bottom',
                overlaying='x' # CRITICAL: Overlay on main axis to allow visibility without claiming domain
             )

    # update the height if requested
    if self.height:
        layout |= dict(height=self.height)

    # Use the same margin calculation as in _return_html_plot_without_hoversubplots,
    # leaving room for axis titles when present
    has_y_title = any(getattr(plot, 'y_title', '') for plot in self.plots)
    layout |= {'margin': dict(l=60 if has_y_title else 0,
                              r=0,
                              t=42 if self.title else 25,
                              b=50 if bottom_x_title else 25)}

    # #############################################
    # ########## Pre figure creation logic ########
    # #############################################
    subplots_data = []

    # create the initial plots
    for row_id, plot in enumerate(self.plots, 1):
        for i in range(len(plot.x_axis)):
            kwargs = _trace_kwargs(plot, plot_type, i, allow_horizontal=False)
            kwargs |= {
                'xaxis': 'x', # ALL traces go to the main axis for sync
                'yaxis': f'y{row_id}' if row_id > 1 else 'y',
                'showlegend': self.showlegend
            }
            subplot = plot_type(**kwargs)
            subplots_data.append(subplot)

    # Ghost Trace Injection for Upper Subplots
    # We need to add invisible traces to the phantom axes (xaxis2, xaxis3...)
    # to force Plotly to render them, otherwise they stay hidden.
    for row_id in range(1, total_plots): # Skip the last subplot (which uses the real axis)
        phantom_xaxis_name = f'xaxis{row_id + 1}' # matches the creation logic above

        # Use the first data point from the plot to ensure the axis range isn't distorted
        # Default to 0 if no data exists (edge case)
        try:
            ghost_x = plot.x_axis[0][0]
            ghost_y = plot.y_axis[0][0]
        except (IndexError, TypeError):
            ghost_x = 0
            ghost_y = 0

        ghost_trace = go.Scatter(
            x=[ghost_x], y=[ghost_y],
            xaxis=phantom_xaxis_name.replace('axis', ''), # x2, x3...
            yaxis=f'y{row_id}' if row_id > 1 else 'y',
            opacity=0,
            showlegend=False,
            hoverinfo='skip'
        )
        subplots_data.append(ghost_trace)

    # #############################################
    # ########## figure creation logic ############
    # #############################################
    fig = go.Figure(data=subplots_data, layout=layout)

    # #############################################
    # ########## Post figure creation logic #######
    # #############################################

    # Add subplot titles as annotations - place them just above each subplot
    for row_id, plot in enumerate(self.plots, 1):
        if plot.title:
            # Get the domain for this subplot
            domain = domains[row_id - 1]

            # Position the title at the top of the domain with a small offset
            y_position = domain[1] + 0  # Slightly above the top of the plot, no offset needed to avoid overlapping

            # Add annotation as title for this subplot
            fig.add_annotation(
                xref="paper",
                yref="paper",
                x=0.5,  # Center horizontally
                y=y_position,
                text=plot.title,
                showarrow=False,
                font=dict(size=16, color="black"),
                yanchor="bottom",
                xanchor="center"
            )

    for row_id, plot in enumerate(self.plots, 1):
        # add custom v_rects over the created figure
        _add_rects(fig,
                   plot,
                   row_id,
                   {'xref': 'x', 'yref': f'y{row_id}'},
                   include_hrects=False)

        _add_x_annotations(fig,
                           plot,
                           row_id,
                           annotation_xref='x')

        # add custom h_rects over the created figure
        _add_rects(fig,
                   plot,
                   row_id,
                   {'xref': 'x', 'yref': f'y{row_id}'},
                   include_vrects=False)

        # if there are any forced limits specified, apply them for the relevant subplots
        if plot.forced_y_limits:
            fig.update_layout(
                {f'yaxis{row_id}': dict(range=[plot.forced_y_limits[0], plot.forced_y_limits[1]])}
            )

        if hasattr(plot, 'use_full_number_format') and plot.use_full_number_format:
            # Update layout for specific y-axis
            yaxis_key = f'yaxis{row_id}' if row_id > 1 else 'yaxis'
            fig.update_layout(
                {yaxis_key: dict(_full_number_format())}
            )

            # Update x-axis only if it's numeric (not datetime)
            if _is_numeric_x_axis(plot):
                fig.update_layout(
                    xaxis=dict(_full_number_format())
                )

        # apply any force_show_until_current_datetime and/ or grey_out_missing_data_until_current_datetime constrains
        _apply_datetime_constraints(fig,
                                    plot,
                                    row_id,
                                    {'xref': 'x', 'yref': f'y{row_id}'})

    # FAKE XAXIS ANNOTATIONS DISABLED for now as it looks bad when a large number of datapoints are plotted
    # # create and add the fake x axis values via annotations for each subplot except the last bottom one
    # if len(self.plots) > 1:
    #     annotations = []
    #     for row_id, plot in enumerate(self.plots[:-1], 1): # skip the last subplot
    #         relevant_y_axis_name = f'yaxis{row_id}' if row_id > 1 else 'yaxis'
    #         domain = y_domains[relevant_y_axis_name]
    #         location_y = domain[0]
    #         for tick, text in zip(self.plots[0].x_axis[0],
    #                               self.plots[0].x_axis[0]):
    #             annotations.append(dict(
    #                 x=tick,
    #                 y=location_y,
    #                 text=str(text),
    #                 showarrow=False,
    #                 xanchor="center",
    #                 yanchor="top",
    #                 xref="x",
    #                 yref="paper",
    #                 font=dict(size=10, color="gray")
    #             ))
    #     fig.update_layout(
    #         annotations=annotations
    #     )

    for plot in self.plots:
        _apply_bar_layout(fig, plot)

    if show_fig:
        fig.show()

    return fig.to_html(include_plotlyjs=include_plotlyjs,
                       full_html=full_html)
