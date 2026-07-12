'''
Scene: Architecture Diagram
- System layers stacked vertically
- 2-6 layers with labels and optional descriptions
- Adaptive font sizing
- AI predictive keys: layers, components, blocks, parts, stack, systems
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_architecture_diagram(slide=None):
    data = slide.get('content', {})
    title = data.get('title') or data.get('heading', '')
    layers = (data.get('layers') or data.get('components') or data.get('blocks')
              or data.get('parts') or data.get('stack') or data.get('systems') or [])

    if isinstance(layers, list) and layers and isinstance(layers[0], str):
        layers = [{'name': l} for l in layers]

    num = len(layers[:6])
    total_len = sum(len(str(l.get('name', '')) + str(l.get('description', ''))) for l in layers)

    if num > 5 or total_len > 300:
        name_font, desc_font = '\\small', '\\scriptsize'
        max_name, max_desc = 50, 60
    elif num > 3 or total_len > 180:
        name_font, desc_font = '\\normalsize', '\\footnotesize'
        max_name, max_desc = 60, 80
    else:
        name_font, desc_font = '\\large', '\\normalsize'
        max_name, max_desc = 70, 100

    layer_colors = [
        ('52, 152, 219', '41, 128, 185'),
        ('46, 204, 113', '39, 174, 96'),
        ('155, 89, 182', '142, 68, 173'),
        ('241, 196, 15', '243, 156, 18'),
        ('231, 76, 60', '192, 57, 43'),
        ('26, 188, 156', '22, 160, 133'),
    ]

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    if title:
        content.append(f'{{\\sffamily\\Large\\textbf{{{_escape(title)[:50]}}}}}')
        content.append('\\vspace{0.3cm}')

    for i, layer in enumerate(layers[:6]):
        name = _escape(str(layer.get('name') or layer.get('label') or layer.get('title', '')))[:max_name]
        desc = _escape(str(layer.get('description') or layer.get('subtitle', '')))[:max_desc]
        rgb_main, rgb_dark = layer_colors[i % len(layer_colors)]

        content.append(f'\\definecolor{{arch_l{i}}}{{RGB}}{{{rgb_main}}}')
        content.append(f'\\definecolor{{arch_l{i}_d}}{{RGB}}{{{rgb_dark}}}')

        if desc:
            content.append(
                f'\\begin{{tcolorbox}}['
                f'colback=arch_l{i}!8, colframe=arch_l{i}!70, arc=6pt, boxrule=1.5pt, '
                f'halign=center, left=12pt, right=12pt, top=6pt, bottom=6pt, '
                f'width=0.75\\textwidth]'
            )
            content.append(f'{{\\sffamily {name_font}\\textcolor{{arch_l{i}_d}}{{\\textbf{{{name}}}}}}}')
            content.append(f'\\\\[2pt]')
            content.append(f'{{\\sffamily {desc_font} {desc}}}')
        else:
            content.append(
                f'\\begin{{tcolorbox}}['
                f'colback=arch_l{i}!8, colframe=arch_l{i}!70, arc=6pt, boxrule=1.5pt, '
                f'halign=center, left=12pt, right=12pt, top=6pt, bottom=6pt, '
                f'width=0.75\\textwidth]'
            )
            content.append(f'{{\\sffamily {name_font}\\textcolor{{arch_l{i}_d}}{{\\textbf{{{name}}}}}}}')

        content.append('\\end{tcolorbox}')

        if i < min(num, 6) - 1:
            content.append('\\vspace{-4pt}')
            content.append('{\\centering\\sffamily\\tiny$\\downarrow$}')
            content.append('\\vspace{-4pt}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
