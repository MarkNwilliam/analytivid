'''
Scene: Checklist / Steps
- Numbered steps with checkmark icons
- Adaptive font sizing
- AI predictive keys: steps, tasks, items, checklist
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_checklist(slide=None):
    data = slide.get('content', {})
    title = data.get('title') or data.get('heading', '')
    items = (data.get('steps') or data.get('tasks') or data.get('items')
             or data.get('checklist') or data.get('points', []))

    num = len(items)
    total_len = 0
    for i in items:
        if isinstance(i, dict):
            total_len += len(str(i.get('text', '')))
        else:
            total_len += len(str(i))

    if num > 8 or total_len > 400:
        item_font, num_font = '\\small', '\\large'
        max_item = 70
    elif num > 5 or total_len > 250:
        item_font, num_font = '\\normalsize', '\\Large'
        max_item = 90
    else:
        item_font, num_font = '\\large', '\\huge'
        max_item = 110

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{cl_green}{RGB}{39, 174, 96}',
        '\\definecolor{cl_bg}{RGB}{234, 250, 241}',
        '\\definecolor{cl_border}{RGB}{46, 204, 113}',
    ])

    if title:
        content.append(f'{{\\sffamily\\Large\\textbf{{{_escape(title)[:50]}}}}}')
        content.append('\\vspace{0.3cm}')

    for i, item in enumerate(items[:12]):
        if isinstance(item, dict):
            text = _escape(str(item.get('text') or item.get('description') or item.get('name', '')))[:max_item]
            done = item.get('done') or item.get('completed') or item.get('checked', False)
        else:
            text = _escape(str(item))[:max_item]
            done = False

        check = '\\ding{51}' if done else f'\\textbf{{{i+1}}}'
        bg = 'cl_bg' if done else 'white'

        content.append(
            f'\\begin{{tcolorbox}}[colback={bg}, colframe=cl_border!40, '
            f'arc=6pt, boxrule=1pt, left=8pt, right=8pt, top=4pt, bottom=4pt]'
        )
        content.append(
            f'\\textcolor{{cl_green}}{{\\textbf{{{check}}}}}\\quad '
            f'{{\\sffamily {item_font} {text}}}'
        )
        content.append('\\end{tcolorbox}')
        if i < min(num, 12) - 1:
            content.append('\\vspace{0.08cm}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
