'''
Scene: Horizontal Bar Chart
- adjustbox overflow protection
- Adaptive font sizing
- Category name truncation
- Predictive key support
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_bar_chart_horizontal(slide=None):
    data = slide.get('content', {})
    title = data.get('title', 'Bar Chart')
    categories = data.get('categories') or data.get('labels') or data.get('items', ['Cat 1', 'Cat 2', 'Cat 3'])
    series = data.get('series') or data.get('data', [{'name': 'Series 1', 'values': [10, 20, 30]}])

    num_cats = len(categories)

    # ── Adaptive font sizing ──────────────────────────────────────
    if num_cats > 15:
        font_cmd = '\\tiny'
        max_cat_len = 15
    elif num_cats > 10:
        font_cmd = '\\scriptsize'
        max_cat_len = 18
    elif num_cats > 7:
        font_cmd = '\\footnotesize'
        max_cat_len = 22
    else:
        font_cmd = '\\small'
        max_cat_len = 30

    safe_cats = [escape_latex(str(c))[:max_cat_len] for c in categories]
    yticklabels = '{' + ','.join(safe_cats) + '}'
    indices = [str(i + 1) for i in range(num_cats)]
    ytick_range = '{' + ','.join(indices) + '}'

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}')
    content.append(f'  \\begin{{axis}}[title={{{escape_latex(title)}}},')
    content.append('    xbar,')
    content.append('    y axis line style={opacity=0},')
    content.append('    axis x line=none,')
    content.append('    tickwidth=0pt,')
    content.append('    enlarge y limits=0.4,')
    content.append('    enlarge x limits=0.15,')
    content.append(f'    ytick={{{",".join(indices)}}},')
    content.append(f'    yticklabels={yticklabels},')
    content.append('    nodes near coords,')
    content.append('    legend style={at={(0.5,-0.15)}, anchor=north, legend columns=-1},')
    content.append(f'    font=\\sffamily{{{font_cmd}}}')
    content.append('  ]')

    legend_names = []
    for s in series:
        name = s.get('name', 'Series')
        legend_names.append(name)
        values = s.get('values', [])
        coords_list = []
        for i, val in enumerate(values):
            if i < num_cats:
                coords_list.append(f'({val},{i + 1})')
        coords_str = ' '.join(coords_list)
        content.append(f'    \\addplot coordinates {{ {coords_str} }};')

    if legend_names:
        legend_str = ', '.join([escape_latex(n)[:20] for n in legend_names])
        content.append(f'    \\legend{{{legend_str}}}')

    content.append('  \\end{axis}')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
