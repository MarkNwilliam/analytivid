'''
Scene: Circular Diagram
- Fixed None.extend bug and condition logic
- adjustbox overflow protection
- Label truncation for long text
- Supports 3-6 items (not just 4)
'''
from typing import Dict, List

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_circular_diagram(slide=None):
    data = slide.get('content', {})
    labels = data.get('labels') or data.get('items') or data.get('nodes', [])

    if not labels:
        content = ['\\begin{center}', '\\textit{No labels provided.}', '\\end{center}']
        return content

    n = len(labels)
    safe_labels = [escape_latex(str(l))[:25] for l in labels]

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    if n == 4:
        content.append('\\begin{tikzcd}')
        content.append(f'{safe_labels[0]} \\arrow[d]              & {safe_labels[1]} \\arrow[l, bend right] \\\\')
        content.append(f'{safe_labels[2]} \\arrow[r, bend right] & {safe_labels[3]} \\arrow[u]')
        content.append('\\end{tikzcd}')
    elif n == 3:
        content.append('\\begin{tikzcd}')
        content.append(f'{safe_labels[0]} \\arrow[r] & {safe_labels[1]} \\\\')
        content.append(f'& {safe_labels[2]} \\arrow[ul, bend right]')
        content.append('\\end{tikzcd}')
    elif n >= 5:
        # Use circular layout with tikz for 5+ items
        import math
        content.append('\\begin{tikzpicture}')
        content.append(f'\\node[draw, circle, minimum size=1.5cm, font=\\small\\bfseries] (center) at (0,0) {{{data.get("center", "")}}};')
        for i, lbl in enumerate(safe_labels):
            angle = 90 - (360 * i / n)
            x = 3.5 * math.cos(math.radians(angle))
            y = 3.5 * math.sin(math.radians(angle))
            content.append(f'\\node[draw, circle, fill=blue!10, minimum size=1.2cm, font=\\tiny\\bfseries] (n{i}) at ({x:.2f}, {y:.2f}) {{{lbl}}};')
            content.append(f'\\draw[->, thick, blue!60] (center) -- (n{i});')
        content.append('\\end{tikzpicture}')
    else:
        # Fallback: simple list
        content.append('\\begin{itemize}')
        for lbl in safe_labels:
            content.append(f'\\item {lbl}')
        content.append('\\end{itemize}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
