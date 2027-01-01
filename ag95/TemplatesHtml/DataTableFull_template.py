from datetime import datetime
from django.conf import settings
from django import setup
from django import template
from ag95.PlotlyRelated.core import (SinglePlot,
                                     ScatterPlotDef,
                                     BarPlotDef,
                                     CategoryBarPlotDef)

settings.configure(TEMPLATES=[
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'APP_DIRS': False,  # we have no apps
    },
])
setup()

if __name__ == '__main__':

    with open('DataTableFull_template.html', 'r') as html_template:
        t = template.Template(html_template.read())

    months = list(range(1, 13))
    revenue = [42, 48, 51, 47, 60, 66, 72, 69, 75, 81, 78, 88]
    profit = [12, 15, 16, 14, 20, 22, 25, 23, 27, 30, 28, 33]
    sales = [120, 135, 128, 142, 150, 161, 155, 170, 178, 182, 190, 198]
    returns = [8, 10, 7, 12, 9, 11, 10, 13, 12, 14, 11, 15]

    charts = [
        SinglePlot(plot=ScatterPlotDef(
            x_axis=[months, months],
            y_axis=[revenue, profit],
            name=['Revenue', 'Profit'],
            colors=['#1565c0', '#2e7d32'],
            title='Monthly Revenue vs Profit',
            height=380,
            x_title='Month',
            y_title='Amount (k$)',
            mode='lines+markers',
        )).return_html_ScatterPlot(full_html=False),
        SinglePlot(plot=BarPlotDef(
            x_axis=[months, months],
            y_axis=[sales, returns],
            name=['Sales', 'Returns'],
            colors=['#1565c0', '#c62828'],
            title='Sales and Returns by Month',
            height=380,
            x_title='Month',
            y_title='Units',
            barmode='group',
            text=[sales, returns],
        )).return_html_BarPlot(full_html=False),
        SinglePlot(plot=CategoryBarPlotDef(
            categories=['North', 'South', 'East', 'West', 'Central'],
            values=[[120, 95, 140, 110, 105],
                    [100, 80, 130, 90, 95]],
            names=['Q1', 'Q2'],
            colors=['#1565c0', '#ff9800'],
            title='Regional Sales by Quarter',
            y_title='Revenue (k$)',
            height=360,
        )).return_html_CategoryBarPlot(full_html=False),
    ]

    # Table 1: transaction log with colored status cells
    statuses = [('Completed', '#1b5e20'), ('Pending', '#ef6c00'), ('Failed', '#c62828')]
    table1_rows = []
    for i in range(1, 31):
        status, color = statuses[i % 3]
        table1_rows.append([
            {'text_color': '#374151', 'text': f'TX-{1000 + i}'},
            {'text_color': '#1f2937', 'text': f'Customer {i}'},
            {'text_color': '#1565c0', 'text': f'{1200 + i * 37:,}'},
            {'text_color': color, 'text': status},
        ])

    # Table 2: column_widths showcase
    products = ['Widget A', 'Widget B', 'Gadget X', 'Gadget Y', 'Tool Pro',
                'Tool Lite', 'Sensor 1', 'Sensor 2', 'Module Z', 'Module W',
                'Cable Kit', 'Power Unit', 'Adapter', 'Dock', 'Hub']
    table2_rows = []
    for idx, name in enumerate(products):
        table2_rows.append([
            {'text_color': '#374151', 'text': f'P-{200 + idx}'},
            {'text_color': '#1f2937', 'text': name},
            {'text_color': '#2e7d32', 'text': str(50 + idx * 7)},
            {'text_color': '#1565c0', 'text': f'{19.99 + idx * 4.5:.2f}'},
        ])

    # Table 3: Plotly-in-table
    table3_rows = []
    for i in range(6):
        trend_html = SinglePlot(plot=ScatterPlotDef(
            x_axis=[[1, 2, 3, 4, 5]],
            y_axis=[[2 + i, 2, 3, 4 + i, 5]],
            name=[f'Trend {i + 1}'],
            colors=['#1565c0'],
            height=120,
        )).return_html_ScatterPlot(full_html=False)
        table3_rows.append([
            {'text_color': '#374151', 'text': f'Metric {i + 1}'},
            {'text_color': 'black', 'text': trend_html},
            {'text_color': '#1565c0', 'text': f'{90 + i * 2}%'},
        ])

    c = template.Context({
        'page_title': 'DataTableFull Showcase - Sales Analytics Dashboard',
        'breadcrumbs': [
            {'label': 'Home', 'href': '#'},
            {'label': 'Reports', 'href': '#'},
            {'label': 'Sales Analytics', 'href': '#', 'active': True},
        ],
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'footer': 'ag95 DataTableFull demo | Generated with ag95',
        'metric_cards': [
            {'title': 'Total Revenue', 'value': '$1.24M'},
            {'title': 'Active Users', 'value': '8,420'},
            {'label': 'Conversion Rate', 'value': '3.42%'},
            {'title': 'Uptime', 'value': '99.98%'},
            {'title': 'Avg Order Value', 'value': '$148.50'},
            {'title': 'Open Tickets', 'value': '27'},
        ],
        'charts': charts,
        'tables': [
            {'table_id': 'tbl_transactions',
             'table_title': 'Recent Transactions',
             'table_subtitle': 'Last 30 transactions with status coloring.',
             'headers': ['Transaction ID', 'Customer', 'Amount', 'Status'],
             'restrict_width_columns': str([0]),
             'order': {'columnID': 2, 'direction': 'desc'},
             'pageLength': 8,
             'rows': table1_rows},
            {'table_id': 'tbl_inventory',
             'table_title': 'Inventory Snapshot',
             'table_subtitle': 'Demonstrates fixed column widths via <code>column_widths</code>.',
             'headers': ['Product ID', 'Product', 'Stock', 'Price'],
             'column_widths': ['12%', '43%', '20%', '25%'],
             'order': {'columnID': 1, 'direction': 'asc'},
             'pageLength': 5,
             'rows': table2_rows},
            {'table_id': 'tbl_trends',
             'table_title': 'Metric Trends',
             'table_subtitle': 'Embedded Plotly charts inside table cells.',
             'headers': ['Metric', 'Trend', 'Value'],
             'restrict_width_columns': str([0, 2]),
             'order': {'columnID': 0, 'direction': 'asc'},
             'pageLength': 5,
             'rows': table3_rows},
        ],
    })

    with open('DataTableFull.html', 'w') as html_out:
        html_out.write(t.render(c))

    print('Generated DataTableFull.html successfully.')