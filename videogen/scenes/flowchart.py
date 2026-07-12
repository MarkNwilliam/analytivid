'''
Scene: Flowchart
- adjustbox overflow protection
- Adaptive spacing by node count
- Label truncation for long text
- Predictive key support (nodes/arrows/edges)
'''
from typing import Dict, List

def escape_latex(text=None):
    if text is None: return ""
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}'),
                     ('^','\\textasciicircum{}')]:
        text = text.replace(ch, rep)
    return text

def generate_flowchart(slide=None):
    data = slide.get('content', {})
    nodes = data.get('nodes', [])
    edges = data.get('edges') or data.get('arrows', [])

    from .design_system import wrap_text_label

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    # ── Adaptive sizing ───────────────────────────────────────────
    node_count = len(nodes)
    if node_count > 12:
        font_cmd = '\\tiny'
        box_w, box_h = '2.5cm', '1.0cm'
        x_sp, y_sp = 3.8, 2.2
        diamond_w, diamond_h = '2.0cm', '2.0cm'
    elif node_count > 8:
        font_cmd = '\\scriptsize'
        box_w, box_h = '2.8cm', '1.2cm'
        x_sp, y_sp = 4.2, 2.5
        diamond_w, diamond_h = '2.3cm', '2.3cm'
    elif node_count > 5:
        font_cmd = '\\footnotesize'
        box_w, box_h = '3.2cm', '1.4cm'
        x_sp, y_sp = 4.8, 2.8
        diamond_w, diamond_h = '2.5cm', '2.5cm'
    else:
        font_cmd = '\\small'
        box_w, box_h = '3.5cm', '1.5cm'
        x_sp, y_sp = 5.0, 3.0
        diamond_w, diamond_h = '2.8cm', '2.8cm'

    max_label_len = 30 if node_count > 8 else 35

    content.append('\\begin{tikzpicture}[')
    content.append('    scale=0.8, transform shape,')
    content.append(f'    box/.style={{rectangle, draw=blue!70, line width=1.5pt, fill=blue!15, '
                   f'text width={box_w}, text centered, minimum height={box_h}, '
                   f'rounded corners=3pt, font={font_cmd}\\bfseries, inner sep=5pt}},')
    content.append(f'    decision/.style={{diamond, draw=orange!70, line width=1.5pt, fill=orange!15, '
                   f'text width={diamond_w}, text centered, inner sep=2pt, '
                   f'font={font_cmd}\\bfseries, minimum width={diamond_w}, minimum height={diamond_h}}}')
    content.append(']')

    id_map = {}
    cols = 3

    for i, node in enumerate(nodes):
        raw_id = str(node.get('id', i))
        safe_id = 'n_' + ''.join(c for c in raw_id if c.isalnum())
        id_map[raw_id] = safe_id

        node_type = node.get('type', 'box')
        label = escape_latex(node.get('label', node.get('text', node.get('name', ''))))
        # Wrap long labels at word boundaries instead of hard truncating
        if len(label) > max_label_len:
            label_lines = wrap_text_label(label, max_line_len=max_label_len)
            label = ' '.join(label_lines)[:max_label_len]

        row = i // cols
        col = i % cols
        x = col * x_sp
        y = -row * y_sp

        content.append(f'\\node[{node_type}] ({safe_id}) at ({x}, {y}) {{{label}}};')

    if edges:
        content.append('')
        for edge in edges:
            raw_from = str(edge.get('from', ''))
            raw_to = str(edge.get('to', ''))
            from_node = id_map.get(raw_from, 'n_' + ''.join(c for c in raw_from if c.isalnum()))
            to_node = id_map.get(raw_to, 'n_' + ''.join(c for c in raw_to if c.isalnum()))
            label = escape_latex(edge.get('label', edge.get('text', '')))

            if label:
                # Wrap edge labels too
                if len(label) > 20:
                    label_lines = wrap_text_label(label, max_line_len=20)
                    label = ' '.join(label_lines)[:20]
                content.append(
                    f'\\draw[->, thick, shorten >=2pt, shorten <=2pt] '
                    f'({from_node}) -- node[above, sloped, font=\\tiny] {{{label}}} ({to_node});'
                )
            else:
                content.append(
                    f'\\draw[->, thick, shorten >=2pt, shorten <=2pt] '
                    f'({from_node}) -- ({to_node});'
                )

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
