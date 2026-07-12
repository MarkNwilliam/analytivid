'''
Scene: Abstraction Levels Diagram
- adjustbox overflow protection
- Predictive key support (top/bottom, layers, boxes)
- Text escaping and truncation
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_abstraction_levels(slide=None):
    data = slide.get('content', {})

    grad_top = escape_latex(str(
        data.get('gradient_top') or data.get('top_label') or data.get('high_label', 'High Level Concepts')
    ))[:30]
    grad_bot = escape_latex(str(
        data.get('gradient_bottom') or data.get('bottom_label') or data.get('low_label', 'Low Level Details')
    ))[:30]

    # ── Predictive: support both box1/box2/box3 and layers list ───
    def _parse_box(raw, defaults):
        if isinstance(raw, dict):
            title = escape_latex(str(raw.get('title') or raw.get('name') or raw.get('label', defaults['title'])))[:25]
            items = [escape_latex(str(it))[:30] for it in (raw.get('items') or raw.get('points') or [])]
            if not items:
                items = [escape_latex(str(it))[:30] for it in defaults['items']]
            return title, items
        return defaults['title'], defaults['items']

    default_boxes = [
        {'title': 'Top Layer', 'items': ['Item A', 'Item B']},
        {'title': 'Middle Layer', 'items': ['Item C', 'Item D']},
        {'title': 'Bottom Layer', 'items': ['Item E', 'Item F']},
    ]

    layers = data.get('layers') or data.get('levels', [])
    if layers:
        boxes = []
        for i, layer in enumerate(layers[:3]):
            if isinstance(layer, str):
                boxes.append({'title': layer, 'items': []})
            else:
                boxes.append(layer)
        while len(boxes) < 3:
            boxes.append(default_boxes[len(boxes)])
    else:
        boxes = [
            data.get('box1') or data.get('layer1') or data.get('level1', default_boxes[0]),
            data.get('box2') or data.get('layer2') or data.get('level2', default_boxes[1]),
            data.get('box3') or data.get('layer3') or data.get('level3', default_boxes[2]),
        ]

    b3_title, b3_items = _parse_box(boxes[2], default_boxes[2])
    b2_title, b2_items = _parse_box(boxes[1], default_boxes[1])
    b1_title, b1_items = _parse_box(boxes[0], default_boxes[0])

    legend1 = data.get('legend1') or data.get('legend_top', ['Legend 1'])
    legend2 = data.get('legend2') or data.get('legend_mid', ['Legend 2'])
    legend3 = data.get('legend3') or data.get('legend_bot', ['Legend 3'])
    axis_left = escape_latex(str(data.get('axis_left') or data.get('left_axis', 'Left Axis')))[:20]
    axis_right = escape_latex(str(data.get('axis_right') or data.get('right_axis', 'Right Axis')))[:20]

    def build_items(items):
        if not items: return ""
        return "\n".join([f"\\item {item}" for item in items[:6]])

    content = [
        '\\begin{center}',
        '\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}',
        '\\begin{tikzpicture}[font=\\sffamily]',
        '  \\tikzset{',
        '     box/.style    = { rounded corners = 5pt, align = left, font = \\footnotesize,',
        '                       text width = 3.45cm, blur shadow = {shadow blur steps = 15} },',
        '     legend/.style = { font = \\bfseries, align = right, text width = 3.4cm},',
        '  }'
    ]

    content.append('  \\node [shade, blur shadow = {shadow blur steps = 15}, text width = 1.0\\textwidth,')
    content.append('    top color = black, bottom color = red!70!black, text = white, font = \\bfseries\\large] (A)')
    content.append(f'    {{{grad_top} \\\\ \\vspace{{0.5\\textwidth}} \\\\ {grad_bot}}};')

    content.append('  \\node [box, below left = -4.5cm and -3.85cm of A, fill = green!40!white] (DE)')
    content.append(f'    {{\\underline{{\\bfseries {b3_title}}}')
    content.append('      \\begin{itemize} \\setlength{\\itemindent} {-.5cm}')
    content.append(build_items(b3_items))
    content.append('      \\end{itemize}')
    content.append('    };')

    content.append('  \\node [box, above right = -3.5cm and .5cm of DE,')
    content.append('    minimum height=0.55\\textwidth, fill = yellow!60!white, text depth = 0.35\\textwidth] (AB)')
    content.append(f'    {{ \\underline{{\\bfseries {b2_title}}}')
    content.append('        \\begin{itemize} \\setlength{\\itemindent}{-.5cm}')
    content.append(build_items(b2_items))
    content.append('        \\end{itemize}')
    content.append('    };')

    content.append('  \\node [box, above right = -2.cm and .5cm of AB, fill = blue!20!white] (SD)')
    content.append(f'    {{ \\underline{{\\bfseries {b1_title}}}')
    content.append('      \\begin{itemize} \\setlength{\\itemindent}{-.5cm}')
    content.append(build_items(b1_items))
    content.append('      \\end{itemize}')
    content.append('    };')

    legend1_str = " \\\\ ".join([escape_latex(str(l))[:15] for l in (legend1 if isinstance(legend1, list) else [legend1])])
    legend2_str = " \\\\ ".join([escape_latex(str(l))[:15] for l in (legend2 if isinstance(legend2, list) else [legend2])])
    legend3_str = " \\\\ ".join([escape_latex(str(l))[:15] for l in (legend3 if isinstance(legend3, list) else [legend3])])
    content.append(f'  \\node [legend, above left = -1.25cm and 4.75cm of AB] (HA) {{ {legend1_str} }};')
    content.append(f'  \\node [legend, below = 1.5cm of HA] (MA) {{ {legend2_str} }};')
    content.append(f'  \\node [legend, below = 1.5cm of MA] (LA) {{ {legend3_str} }};')

    content.append(f'  \\node [below = 1.25cm of AB, font = \\large\\bfseries ] (d1) {{{axis_left} $\\triangleleft$}};')
    content.append(f'  \\node [right = .5cm of d1, font = \\large\\bfseries ] (d2) {{$\\triangleright$ {axis_right} }};')

    content.append('   \\path [ draw, color = gray, dashed, line width = 2pt ] (d1.south east) + (0.3cm,0) coordinate(x1) -- (x1|-A.north);')
    content.append('   \\path [draw, <->, >=latex, line width = 2pt ] (A.south west) + (-0.25cm,0) coordinate(x2) -- (x2|-A.north);')

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
