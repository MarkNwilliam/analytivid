'''
Scene: Venn Diagram
- adjustbox overflow protection
- Label truncation for long set names/items
- Text escaping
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

def generate_venn_diagram(slide=None):
    data = slide.get('content', {})
    sets = data.get('sets') or data.get('circles', [])
    intersections = data.get('intersections') or data.get('overlaps', [])

    # Normalize sets
    if sets and isinstance(sets[0], str):
        sets = [{'name': s} for s in sets]
    while len(sets) < 3:
        sets.append({'name': f'Set {len(sets)+1}'})

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[very thick, fill opacity=0.35, text opacity=1]')
    content.append('  \\filldraw[red!70] (90:1.8) circle (2.8);')
    content.append('  \\filldraw[green!70] (210:1.8) circle (2.8);')
    content.append('  \\filldraw[blue!70] (330:1.8) circle (2.8);')

    angles = [90, 210, 330]
    for i in range(3):
        name = escape_latex(str(sets[i].get('name', f'Set {i+1}')))[:20]
        items = sets[i].get('items') or sets[i].get('elements', [])
        label = name
        if items:
            items_str = ', '.join(escape_latex(str(x))[:15] for x in items[:2])
            label += f'\\\\\\vspace{{2pt}}\\scriptsize {items_str}'
        content.append(
            f'  \\node [font=\\large\\bfseries, text width=3cm, align=center] '
            f'at ({angles[i]}:3.0) {{{label}}};'
        )

    center_text = 'Intersection'
    if intersections:
        for inter in intersections:
            if isinstance(inter, dict) and len(inter.get('sets', [])) >= 3:
                center_text = '\\\\'.join(
                    escape_latex(str(x))[:15] for x in inter.get('items', ['Center'])
                )
    elif data.get('center'):
        center_text = escape_latex(str(data['center']))[:25]

    content.append(
        f'  \\node [font=\\normalsize\\bfseries, text width=2.5cm, align=center] '
        f'at (0,0) {{{center_text}}};'
    )
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
