'''
Scene: Constellation Diagram
- adjustbox overflow protection
- Predictive key support (center/satellites, hub/spokes)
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

def generate_constellation(slide=None):
    data = slide.get('content', {})

    center = escape_latex(str(
        data.get('center') or data.get('hub') or data.get('root') or data.get('title', 'Center')
    ))[:25]
    satellites = data.get('satellites') or data.get('spokes') or data.get('nodes') or data.get('items', [])
    if not satellites:
        satellites = ['Step 1', 'Step 2', 'Step 3']

    safe_sats = [escape_latex(str(s))[:20] for s in satellites]
    all_items = [center] + safe_sats
    items_str = ', '.join(all_items)

    content = [
        '\\begin{center}',
        '\\begin{adjustbox}{max width=0.85\\textwidth, max height=0.8\\textheight, keepaspectratio}',
        '\\smartdiagram[constellation diagram]{' + items_str + '}',
        '\\end{adjustbox}',
        '\\end{center}'
    ]
    return content
