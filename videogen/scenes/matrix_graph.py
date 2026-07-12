'''
Scene: Matrix Graph
- adjustbox overflow protection
- Adaptive cell sizing by matrix dimensions
- Label truncation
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

def generate_matrix_graph(slide=None):
    data = slide.get('content', {})
    matrix_data = data.get('matrix') or data.get('grid', [])
    edges = data.get('edges') or data.get('connections', [])
    config = data.get('config', {})

    rows = len(matrix_data)
    cols = max(len(row) for row in matrix_data) if matrix_data else 2

    # ── Adaptive sizing ───────────────────────────────────────────
    total_cells = rows * cols
    if total_cells > 16:
        cell_w, cell_h, font_cmd = '2.2cm', '1.0cm', '\\tiny\\bfseries'
        row_sep, col_sep = '3.0em', '3.5em'
        label_font = '\\tiny'
        max_label = 12
    elif total_cells > 9:
        cell_w, cell_h, font_cmd = '2.8cm', '1.2cm', '\\scriptsize\\bfseries'
        row_sep, col_sep = '3.5em', '4.5em'
        label_font = '\\scriptsize'
        max_label = 15
    else:
        cell_w, cell_h, font_cmd = '3.5cm', '1.5cm', '\\small\\bfseries'
        row_sep, col_sep = '4.5em', '5.5em'
        label_font = '\\scriptsize'
        max_label = 18

    content = []
    content.append('\\definecolor{slate}{RGB}{44, 62, 80}')
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}')
    content.append('  \\matrix (m) [matrix of nodes, ampersand replacement=\\colsep,')
    content.append(f'    row sep = {config.get("row_sep", row_sep)},')
    content.append(f'    column sep = {config.get("column_sep", col_sep)},')
    content.append(
        f'    nodes = {{draw=slate!80, line width=0.8pt, rounded corners=6pt, '
        f'drop shadow={{opacity=0.2}}, top color=white, bottom color=slate!5, '
        f'text width={cell_w}, text centered, minimum height={cell_h}, '
        f'font=\\sffamily {font_cmd}}}'
    )
    content.append('  ]')
    content.append('  {')

    for row in matrix_data:
        escaped_row = [escape_latex(str(cell))[:max_label] for cell in row]
        content.append('    ' + ' \\colsep '.join(escaped_row) + ' \\\\')
    content.append('  };')

    for edge in edges:
        f = edge.get('from', [1, 1])
        t = edge.get('to', [1, 1])
        label = escape_latex(str(edge.get('label', '')))[:max_label]
        style = edge.get('style', '-{Stealth[length=3mm]}, thick, draw=slate!70')

        if isinstance(f, list) and isinstance(t, list) and (f[0] == t[0] or f[1] == t[1]):
            path_cmd = f"  \\draw [{style}] (m-{f[0]}-{f[1]}) to [bend left=15] "
        else:
            path_cmd = f"  \\draw [{style}] (m-{f[0]}-{f[1]}) -- "

        if label:
            path_cmd += (
                f"node [midway, fill=white, fill opacity=0.9, text opacity=1, "
                f"inner sep=2pt, rounded corners=2pt, font={label_font}\\sffamily\\bfseries] {{{label}}} "
            )

        path_cmd += f"(m-{t[0]}-{t[1]});"
        content.append(path_cmd)

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
