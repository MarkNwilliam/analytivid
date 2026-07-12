'''
Scene: Triangular Triad — v1
- 3 nodes arranged in a triangle
- Supports 6 nodes (Double Triangle / Star of David layout)
- Content-rich boxes with icons and descriptions
- Circular or bidirectional arrows
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                    ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                    ('}','\\}'),('~','\\textasciitilde{}')]
    for char, rep in replacements:
        text = text.replace(char, rep)
    return text

from .design_system import get_color_at

def generate_triangular_triad(slide=None):
    '''Generate a premium triangular triad diagram.'''
    data = slide.get('content', {})
    items = data.get('items', [])
    layout = data.get('layout', 'triangle') # 'triangle' or 'double_triangle'
    
    if not items:
        return ['\\begin{center}\\textit{No items provided for triad.}\\end{center}']

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[>=stealth, thick,')
    content.append('    box/.style={rectangle, rounded corners=12pt, draw=#1, fill=#1!10,')
    content.append('        text width=3.2cm, minimum height=1.8cm, align=center, inner sep=8pt},')
    content.append('    arrow/.style={->, line width=2pt, #1!70, shorten >=5pt, shorten <=5pt}')
    content.append('  ]')
    
    node_code = []
    arrow_code = []
    
    if len(items) == 3 or layout == 'triangle':
        # Coordinates for Equilateral Triangle
        coords = [(90, 'n1'), (210, 'n2'), (330, 'n3')]
        for i, item in enumerate(items[:3]):
            angle, nid = coords[i]
            color = get_color_at(i)
            name = escape_latex(item.get('name', f'Item {i+1}'))
            desc = escape_latex(item.get('desc', ''))
            
            # Scalability: Adjust font based on name length
            title_font = '\\small' if len(name) > 15 else '\\normalsize'
            label = "{" + title_font + "\\textbf{" + name + "}}"
            if desc: 
                desc_font = '\\tiny' if len(desc) > 30 else '\\scriptsize'
                label += "\\\\ {\\rule{2cm}{0.1pt}\\\\ " + desc_font + desc + "}"
            
            node_code.append(f'  \\node[box={color}] ({nid}) at ({angle}:4.2cm) {{{label}}};')
        
        # Arrows
        for i in range(3):
            color = get_color_at(i)
            start = f'n{i+1}'
            end = f'n{(i+1)%3 + 1}'
            arrow_code.append(f'  \\draw[arrow={color}, bend left=20] ({start}) to ({end});')

    elif len(items) >= 6 or layout == 'double_triangle':
        # Two interlocking triangles (Star layout)
        for i, item in enumerate(items[:6]):
            angle = 90 - (i * 60)
            nid = f'n{i+1}'
            color = get_color_at(i)
            name = escape_latex(item.get('name', f'Item {i+1}'))
            desc = escape_latex(item.get('desc', ''))
            
            # Scalability: Tighter layout for 6 nodes
            title_font = '\\footnotesize' if len(name) > 12 else '\\small'
            label = "{" + title_font + "\\textbf{" + name + "}}"
            if desc: 
                desc_font = '\\tiny'
                label += "\\\\ {\\rule{1.5cm}{0.1pt}\\\\ " + desc_font + desc + "}"
            
            node_code.append(f'  \\node[box={color}, text width=2.8cm, minimum height=1.5cm] ({nid}) at ({angle}:4.6cm) {{{label}}};')
        
        # Outer Cycle Arrows
        for i in range(6):
            color = get_color_at(i)
            start = f'n{i+1}'
            end = f'n{(i+1)%6 + 1}'
            arrow_code.append(f'  \\draw[arrow={color}, bend left=15] ({start}) to ({end});')

    content.extend(node_code)
    content.extend(arrow_code)

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
