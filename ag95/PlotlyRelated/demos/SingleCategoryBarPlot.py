"""Manual-review page for SinglePlot.return_html_CategoryBarPlot."""

from pathlib import Path

from ag95 import CategoryBarPlotDef, SinglePlot

if __package__:
    from ._page import DemoCase, DemoSection, render_demo_page
else:
    from _page import DemoCase, DemoSection, render_demo_page


def _case(name: str, what_to_inspect: str | tuple[str, ...], plot: CategoryBarPlotDef) -> DemoCase:
    return DemoCase(name=name,
                    what_to_inspect=what_to_inspect,
                    figure_html=SinglePlot(plot=plot).return_html_CategoryBarPlot(show_fig=False,
                                                                                 full_html=False))


_FRAGMENT_PLOT = CategoryBarPlotDef(categories=['X', 'Y'],
                                    values=[[1, 2]],
                                    names=['Only'],
                                    title='Category bars [fragment]')

_CASES = (
    _case('vertical grouped',
          ('Vertical grouped bars for Alpha/Beta/Gamma/Delta: Series A (10, 14, 8, 12) '
           'in blue and Series B (7, 11, 15, 6) in orange.',
           'Y axis titled "Amount"; legend shows both custom names and colors.'),
          CategoryBarPlotDef(categories=['Alpha', 'Beta', 'Gamma', 'Delta'],
                             values=[[10, 14, 8, 12],
                                     [7, 11, 15, 6]],
                             names=['Series A', 'Series B'],
                             colors=['#1f77b4', '#ff7f0e'],
                             title='Category bars [vertical grouped]',
                             y_title='Amount')),
    _case('horizontal with dynamic height',
          ('Horizontal bars for 15 categories (Item 1..Item 15), Current = 2*i and '
           'Previous = i, with dynamic plot height growing with category count.',
           'NOTE from the manual test: the first category (Item 1) should be at the TOP, '
           'and the figure should be noticeably taller than the 4-category plots.'),
          CategoryBarPlotDef(categories=[f'Item {i}' for i in range(1, 16)],
                             values=[[i * 2 for i in range(1, 16)],
                                     [i for i in range(1, 16)]],
                             names=['Current', 'Previous'],
                             title='Category bars [horizontal with dynamic height]',
                             horizontal=True,
                             x_title='Amount')),
    _case('stacked',
          ('Stacked bars per day (Mon..Thu): Done (3, 5, 2, 8) below Pending '
           '(4, 2, 6, 1), giving totals 7, 7, 8, 9.',
           'Legend shows "Done" and "Pending".'),
          CategoryBarPlotDef(categories=['Mon', 'Tue', 'Wed', 'Thu'],
                             values=[[3, 5, 2, 8],
                                     [4, 2, 6, 1]],
                             names=['Done', 'Pending'],
                             title='Category bars [stacked]',
                             stacked=True)),
    _case('value labels',
          ('Value labels on bars for "Short" (1, 0), "Longer category name" (2.5, 3.14) '
           'and "Mid" (None, 7).',
           'NOTE from the manual test: None and zero values should have no label; '
           'formatted labels should drop trailing zeros (2.5, 3.14, 7).'),
          CategoryBarPlotDef(categories=['Short', 'Longer category name', 'Mid'],
                             values=[[1, 2.5, None],
                                     [0, 3.14, 7]],
                             names=['A', 'B'],
                             title='Category bars [value labels]',
                             show_values=True)),
    _case('empty state',
          ('All values are 0 or None, so no bars are drawn.',
           'NOTE from the manual test: a centered grey "No data" annotation should '
           'appear and the axes should be hidden.'),
          CategoryBarPlotDef(categories=['A', 'B'],
                             values=[[0, None], [None, 0]],
                             names=['A', 'B'],
                             title='Category bars [empty state]')),
    _case('fragment output',
          ('HTML-fragment check: two bars ("Only" = 1, 2) rendered with show_fig=False '
           'and full_html=False, embedded directly into this table cell.',
           'The graph must render inline without a nested <html> document; the console '
           'prints the fragment length and whether it contains <html>.'),
          _FRAGMENT_PLOT),
)

_SECTION = DemoSection(
    title='Single Category Bar Plot – all cases',
    subtitle=[
        'One graph per row, with all cases visible at once.',
        'Compare each graph against the "What to inspect" column.',
    ],
    cases=_CASES,
)


def main(open_browser: bool = True) -> Path:
    html_fragment = SinglePlot(plot=_FRAGMENT_PLOT).return_html_CategoryBarPlot(show_fig=False,
                                                                               full_html=False)
    print(f'Fragment length: {len(html_fragment)} chars, contains <html>: {"<html>" in html_fragment.lower()}')
    return render_demo_page(page_title='Single Category Bar Plot – review',
                            output_filename='SingleCategoryBarPlot.html',
                            sections=[_SECTION],
                            open_browser=open_browser)


if __name__ == '__main__':
    main()
