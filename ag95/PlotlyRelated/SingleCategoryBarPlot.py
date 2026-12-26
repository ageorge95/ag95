from ag95 import CategoryBarPlotDef,\
    SinglePlot

def suite_of_tests():

    # TEST SingleCategoryBarPlot [vertical grouped]
    SinglePlot(plot=CategoryBarPlotDef(categories=['Alpha', 'Beta', 'Gamma', 'Delta'],
                                       values=[[10, 14, 8, 12],
                                               [7, 11, 15, 6]],
                                       names=['Series A', 'Series B'],
                                       colors=['#1f77b4', '#ff7f0e'],
                                       title='Category bars [vertical grouped]',
                                       y_title='Amount')).return_html_CategoryBarPlot(show_fig=True)
    input('You should see SingleCategoryBarPlot [vertical grouped];'
          ' press any key to continue, if the manual test is passed.')

    # TEST SingleCategoryBarPlot [horizontal with dynamic height]
    SinglePlot(plot=CategoryBarPlotDef(categories=[f'Item {i}' for i in range(1, 16)],
                                       values=[[i * 2 for i in range(1, 16)],
                                               [i for i in range(1, 16)]],
                                       names=['Current', 'Previous'],
                                       title='Category bars [horizontal with dynamic height]',
                                       horizontal=True,
                                       x_title='Amount')).return_html_CategoryBarPlot(show_fig=True)
    input('You should see SingleCategoryBarPlot [horizontal with dynamic height];'
          ' NOTE: first category should be at the TOP and height should grow with the number of categories.'
          ' press any key to continue, if the manual test is passed.')

    # TEST SingleCategoryBarPlot [stacked]
    SinglePlot(plot=CategoryBarPlotDef(categories=['Mon', 'Tue', 'Wed', 'Thu'],
                                       values=[[3, 5, 2, 8],
                                               [4, 2, 6, 1]],
                                       names=['Done', 'Pending'],
                                       title='Category bars [stacked]',
                                       stacked=True)).return_html_CategoryBarPlot(show_fig=True)
    input('You should see SingleCategoryBarPlot [stacked];'
          ' press any key to continue, if the manual test is passed.')

    # TEST SingleCategoryBarPlot [value labels]
    SinglePlot(plot=CategoryBarPlotDef(categories=['Short', 'Longer category name', 'Mid'],
                                       values=[[1, 2.5, None],
                                               [0, 3.14, 7]],
                                       names=['A', 'B'],
                                       title='Category bars [value labels]',
                                       show_values=True)).return_html_CategoryBarPlot(show_fig=True)
    input('You should see SingleCategoryBarPlot [value labels];'
          ' NOTE: None and zero values should have no label.'
          ' press any key to continue, if the manual test is passed.')

    # TEST SingleCategoryBarPlot [empty state]
    SinglePlot(plot=CategoryBarPlotDef(categories=['A', 'B'],
                                       values=[[0, None], [None, 0]],
                                       names=['A', 'B'],
                                       title='Category bars [empty state]')).return_html_CategoryBarPlot(show_fig=True)
    input('You should see SingleCategoryBarPlot [empty state];'
          ' NOTE: centered grey "No data" annotation and hidden axes.'
          ' press any key to continue, if the manual test is passed.')

    # TEST SingleCategoryBarPlot [fragment output]
    html_fragment = SinglePlot(plot=CategoryBarPlotDef(categories=['X', 'Y'],
                                                       values=[[1, 2]],
                                                       names=['Only'],
                                                       title='Category bars [fragment]')).return_html_CategoryBarPlot(show_fig=False,
                                                                                                                       full_html=False)
    print(f'Fragment length: {len(html_fragment)} chars, contains <html>: {"<html>" in html_fragment.lower()}')


if __name__ == '__main__':
    print('No automatic tests implemented so far; Please check the expected behavior manually.')

    suite_of_tests()

    print('All tests are PASSED !')
