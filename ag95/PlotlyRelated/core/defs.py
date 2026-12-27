from typing import (List,
                    Dict,
                    Literal)
from datetime import datetime

class ScatterPlotDef:
    def __init__(self,
                 x_axis: List[List],
                 y_axis: List[List],
                 colors: List[str] | bool = None,
                 title: str | bool = None,
                 forced_y_limits: List[int] = None,
                 v_rects: List[Dict] = None,
                 h_rects: List[Dict] = None,
                 name: List = None,
                 force_show_until_current_datetime: bool = False,
                 grey_out_missing_data_until_current_datetime: bool = False,
                 fill_method: List[Literal["tonexty", "tozeroy"]] | bool = None,
                 use_full_number_format: bool = False,
                 x_annotations: List[List] = None,
                 height: int = None,
                 hovermode: str = None,
                 x_range: List = None,
                 empty_text: str = None,
                 showlegend: bool = None,
                 mode: List[str] | str = None,
                 y_title: str = '',
                 x_title: str = ''):

        self.x_axis = x_axis
        self.y_axis = y_axis
        self.colors = colors
        self.title = title
        self.forced_y_limits = forced_y_limits
        self.v_rects = v_rects
        self.h_rects = h_rects
        self.name = name
        self.force_show_until_current_datetime = force_show_until_current_datetime
        self.grey_out_missing_data_until_current_datetime = grey_out_missing_data_until_current_datetime
        self.fill_method = fill_method
        self.use_full_number_format = use_full_number_format
        self.x_annotations = x_annotations
        self.height = height
        self.hovermode = hovermode
        self.x_range = x_range
        self.empty_text = empty_text
        self.showlegend = showlegend
        self.mode = mode
        self.y_title = y_title
        self.x_title = x_title

        self.now = datetime.now()

class BarPlotDef:
    def __init__(self,
                 x_axis: List[List],
                 y_axis: List[List],
                 colors: List[str] | bool = None,
                 title: str | bool = None,
                 forced_y_limits: List[int] = None,
                 v_rects: List[Dict] = None,
                 h_rects: List[Dict] = None,
                 name: List = None,
                 force_show_until_current_datetime: bool = False,
                 grey_out_missing_data_until_current_datetime: bool = False,
                 forced_width: float = 0,
                 use_full_number_format: bool = False,
                 x_annotations: List[List] = None,
                 height: int = None,
                 hovermode: str = None,
                 x_range: List = None,
                 empty_text: str = None,
                 showlegend: bool = None,
                 barmode: Literal['stack', 'group', 'overlay'] = None,
                 bargap: float = None,
                 horizontal: bool = False,
                 reverse_categories: bool = False,
                 base: List[List] | List = None,
                 text: List[List] = None,
                 textposition: str = 'auto',
                 customdata: List[List] = None,
                 hovertemplate: List[str] | str = None,
                 y_title: str = '',
                 x_title: str = ''):

        self.x_axis = x_axis
        self.y_axis = y_axis
        self.colors = colors
        self.title = title
        self.forced_y_limits = forced_y_limits
        self.v_rects = v_rects
        self.h_rects = h_rects
        self.name = name
        self.force_show_until_current_datetime = force_show_until_current_datetime
        self.grey_out_missing_data_until_current_datetime = grey_out_missing_data_until_current_datetime
        self.forced_width = forced_width
        self.use_full_number_format = use_full_number_format
        self.x_annotations = x_annotations
        self.height = height
        self.hovermode = hovermode
        self.x_range = x_range
        self.empty_text = empty_text
        self.showlegend = showlegend
        self.barmode = barmode
        self.bargap = bargap
        self.horizontal = horizontal
        self.reverse_categories = reverse_categories
        self.base = base
        self.text = text
        self.textposition = textposition
        self.customdata = customdata
        self.hovertemplate = hovertemplate
        self.y_title = y_title
        self.x_title = x_title

        self.now = datetime.now()

class HistogramPlotDef:
    def __init__(self,
                 x_axis: List[List],
                 y_axis: List[List],
                 colors: List[str] | bool = None,
                 title: str | bool = None,
                 forced_y_limits: List[int] = None,
                 v_rects: List[Dict] = None,
                 h_rects: List[Dict] = None,
                 name: List = None,
                 force_show_until_current_datetime: bool = False,
                 grey_out_missing_data_until_current_datetime: bool = False,
                 forced_width: float = 0,
                 use_full_number_format: bool = False,
                 x_annotations: List[List] = None,
                 height: int = None,
                 hovermode: str = None,
                 x_range: List = None,
                 empty_text: str = None,
                 showlegend: bool = None,
                 y_title: str = '',
                 x_title: str = ''):

        self.x_axis = x_axis
        self.y_axis = y_axis
        self.colors = colors
        self.title = title
        self.forced_y_limits = forced_y_limits
        self.v_rects = v_rects
        self.h_rects = h_rects
        self.name = name
        self.force_show_until_current_datetime = force_show_until_current_datetime
        self.grey_out_missing_data_until_current_datetime = grey_out_missing_data_until_current_datetime
        self.forced_width = forced_width
        self.use_full_number_format = use_full_number_format
        self.x_annotations = x_annotations
        self.height = height
        self.hovermode = hovermode
        self.x_range = x_range
        self.empty_text = empty_text
        self.showlegend = showlegend
        self.y_title = y_title
        self.x_title = x_title

        self.now = datetime.now()

class CategoryBarPlotDef:
    def __init__(self,
                 categories: List[str],
                 values: List[List] | Dict[str, List],
                 names: List[str] = None,
                 colors: List[str] = None,
                 title: str | bool = None,
                 horizontal: bool = False,
                 stacked: bool = False,
                 show_values: bool = True,
                 y_title: str = '',
                 x_title: str = '',
                 height: int = None,
                 hovermode: str = None,
                 x_range: List = None,
                 empty_text: str = None,
                 showlegend: bool = None):
        if isinstance(values, dict):
            names = names or list(values.keys())
            values = list(values.values())
        self.categories = categories
        self.values = values or []
        self.names = names
        self.colors = colors
        self.title = title
        self.horizontal = horizontal
        self.stacked = stacked
        self.show_values = show_values
        self.y_title = y_title
        self.x_title = x_title
        series_count = len(self.values)
        if height is None:
            height = max(360, min(900, 28 * len(categories) + 120)) if horizontal else 360
        self.height = height
        if hovermode is None:
            if horizontal:
                hovermode = 'y unified' if series_count > 1 else 'closest'
            else:
                hovermode = 'x unified' if series_count > 1 else 'closest'
        self.hovermode = hovermode
        self.x_range = x_range
        self.empty_text = empty_text
        self.showlegend = showlegend if showlegend is not None else series_count > 1
        self.barmode = 'stack' if stacked else 'group'

class GanttPlotDef:
    def __init__(self,
                 lanes: List[str],
                 segments: List[Dict],
                 state_colors: Dict[str, str] = None,
                 state_hovertemplates: Dict[str, str] = None,
                 title: str | bool = None,
                 height: int = None,
                 hovermode: str = None,
                 x_range: List = None,
                 empty_text: str = None,
                 showlegend: bool = None,
                 y_title: str = '',
                 x_title: str = ''):
        self.lanes = lanes or []
        self.segments = segments or []
        self.state_colors = state_colors
        self.state_hovertemplates = state_hovertemplates
        self.title = title
        self.height = height if height is not None else max(360, min(800, 38 * len(self.lanes) + 120))
        self.hovermode = hovermode or 'closest'
        self.x_range = x_range
        self.empty_text = empty_text
        self.showlegend = showlegend
        self.y_title = y_title
        self.x_title = x_title
