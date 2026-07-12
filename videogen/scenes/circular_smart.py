'''
Scene: Circular Smart Diagram
- adjustbox overflow protection
- Step text truncation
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

def generate_circular_smart(slide=None):
    data = slide.get('content', {})
    steps = data.get('steps') or data.get('items') or data.get('nodes', ['Step 1', 'Step 2', 'Step 3', 'Step 4'])

    max_step_len = 20 if len(steps) > 6 else 25
    safe_steps = [escape_latex(str(s))[:max_step_len] for s in steps]
    steps_str = ', '.join(safe_steps)

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\smartdiagram[circular diagram:clockwise]{' + steps_str + '}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
