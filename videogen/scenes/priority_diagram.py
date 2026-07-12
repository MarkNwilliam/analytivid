'''
Scene: Priority Diagram
- adjustbox overflow protection
- Predictive key support (steps/items/nodes)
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

def generate_priority_diagram(slide=None):
    data = slide.get('content', {})
    steps = data.get('steps') or data.get('items') or data.get('nodes') or data.get('levels', ['Step 1', 'Step 2', 'Step 3'])

    safe_steps = [escape_latex(str(s))[:25] for s in steps]
    steps_str = ', '.join(safe_steps)

    content = [
        '\\begin{center}',
        '\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}',
        '\\smartdiagram[priority descriptive diagram]{' + steps_str + '}',
        '\\end{adjustbox}',
        '\\end{center}'
    ]
    return content
