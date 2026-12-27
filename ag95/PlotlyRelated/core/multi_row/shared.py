from ..common import _datetime_range_and_grey

def _bottom_x_title(plots):
    """Return the x_title of the bottom-most row that defines one (shared x axis)."""
    return next((getattr(plot, 'x_title', '') for plot in reversed(plots)
                 if getattr(plot, 'x_title', '')), '')

def _add_rects(fig,
               plot,
               row_id: int,
               rect_kwargs: dict,
               include_vrects: bool = True,
               include_hrects: bool = True):
    if include_vrects and plot.v_rects:
        for _ in plot.v_rects:
            fig.add_vrect(**_ | rect_kwargs)
    if include_hrects and plot.h_rects:
        for _ in plot.h_rects:
            fig.add_hrect(**_ | rect_kwargs)

def _add_x_annotations(fig,
                       plot,
                       row_id: int,
                       shape_xref: str = None,
                       shape_extra_kwargs: dict = None,
                       annotation_xref: str = None):
    if not (hasattr(plot, 'x_annotations') and plot.x_annotations):
        return
    yref = f"y{row_id} domain" if row_id > 1 else "y domain"
    shape_xref = shape_xref or (f"x{row_id}" if row_id > 1 else "x")
    shape_extra_kwargs = shape_extra_kwargs or {}
    annotation_xref = annotation_xref or (f"x{row_id}" if row_id > 1 else "x")
    for prediction in plot.x_annotations:
        # add dashed lines
        fig.add_shape(
            type="line",
            x0=prediction[0],
            x1=prediction[0],
            y0=0,
            y1=1,
            xref=shape_xref,
            yref=yref,
            layer="above",
            line=dict(
                color="Red",
                width=2,
                dash="dash",
            ),
            **shape_extra_kwargs
        )
        # add text annotation
        fig.add_annotation(
            x=prediction[0],
            y=1,   # Place exactly on top of the subplot domain
            xref=annotation_xref,
            yref=yref,
            text=f"{prediction[1]}",
            showarrow=False,
            yanchor="bottom",
            font=dict(
                color="Red",
                size=12
            )
            # Note: in the non-hoversubplots variant we explicitely avoid passing
            # row=row_id, col=1 here because we are using domain refs;
            # passing row/col would override yref to be data-based
        )

def _apply_datetime_constraints(fig,
                                plot,
                                row_id: int,
                                vrect_kwargs: dict):
    xaxis_range, grey_vrect = _datetime_range_and_grey(plot)
    if xaxis_range is None:
        return
    grey = plot.grey_out_missing_data_until_current_datetime
    force = plot.force_show_until_current_datetime

    if grey and not force:
        # mark the missing data up until the current datetime with grey
        fig.add_vrect(**(grey_vrect | vrect_kwargs))

        # limit the plot horizontally, to see the missing data until the current time
        fig.update_xaxes(range=xaxis_range)

    if force and not grey:
        # force show up until the current datetime
        fig.update_xaxes(range=xaxis_range)

    if force and grey:
        # force show up until the current datetime
        fig.update_layout(xaxis_range=xaxis_range)

        # mark the missing data up until the current datetime with grey
        fig.add_vrect(**(grey_vrect | vrect_kwargs))
