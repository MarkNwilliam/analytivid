'''
Scene: Before / After Comparison
- Side-by-side transformation via TikZ
- Adaptive font sizing
- AI predictive keys: before, after, left, right, old, new, current, improved
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def _escape_items(items):
    if isinstance(items, list):
        return [_escape(str(i)) for i in items]
    return [_escape(str(items))]

def generate_before_after(slide=None):
    data = slide.get('content', {})
    before = data.get('before') or data.get('left') or data.get('old') or data.get('current') or {}
    after = data.get('after') or data.get('right') or data.get('new') or data.get('improved') or {}

    from .design_system import wrap_text_bullets

    if isinstance(before, dict):
        before_title = _escape(str(before.get('title') or before.get('heading', 'Before')))[:30]
        before_items = _escape_items(before.get('items') or before.get('points') or before.get('bullets') or before.get('content', []))
    else:
        before_title = 'Before'
        before_items = _escape_items(before)

    if isinstance(after, dict):
        after_title = _escape(str(after.get('title') or after.get('heading', 'After')))[:30]
        after_items = _escape_items(after.get('items') or after.get('points') or after.get('bullets') or after.get('content', []))
    else:
        after_title = 'After'
        after_items = _escape_items(after)

    total_items = len(before_items) + len(after_items)
    max_item_len = max((len(s) for s in before_items + after_items), default=0)

    if total_items > 10 or max_item_len > 60:
        item_font, title_font = '\\small', '\\large'
        max_item = 50
    elif total_items > 6 or max_item_len > 40:
        item_font, title_font = '\\normalsize', '\\Large'
        max_item = 60
    else:
        item_font, title_font = '\\large', '\\LARGE'
        max_item = 75

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{ba_red}{RGB}{231, 76, 60}',
        '\\definecolor{ba_green}{RGB}{39, 174, 96}',
        '\\definecolor{ba_red_bg}{RGB}{253, 237, 236}',
        '\\definecolor{ba_green_bg}{RGB}{234, 250, 241}',
    ])

    content.append('\\noindent')
    # Before box
    content.append('\\begin{minipage}[t]{0.44\\textwidth}')
    content.append(
        '\\begin{tcolorbox}['
        'colback=ba_red_bg, colframe=ba_red!60, arc=8pt, boxrule=1.5pt, '
        'colbacktitle=ba_red, coltitle=white, '
        f'title={{\\sffamily\\textbf{{{before_title}}}}}]'
    )
    for item in before_items[:8]:
        # Wrap long items at word boundaries
        item_text = item[:max_item]
        if len(item) > max_item:
            item_lines = wrap_text_bullets(item, max_line_len=max_item)
            item_text = ' '.join(item_lines)[:max_item]
        content.append(f'\\noindent\\textcolor{{ba_red}}{{\\textbf{{$\\triangleright$}}}}\\quad {{\\sffamily {item_font} {item_text}}}\\\\[3pt]')
    content.append('\\end{tcolorbox}')
    content.append('\\end{minipage}')

    # Arrow
    content.append('\\hfill')
    content.append('{\\sffamily\\Huge\\textcolor{ba_green!60}{$\\Rightarrow$}}')
    content.append('\\hfill')

    # After box
    content.append('\\begin{minipage}[t]{0.44\\textwidth}')
    content.append(
        '\\begin{tcolorbox}['
        'colback=ba_green_bg, colframe=ba_green!60, arc=8pt, boxrule=1.5pt, '
        'colbacktitle=ba_green, coltitle=white, '
        f'title={{\\sffamily\\textbf{{{after_title}}}}}]'
    )
    for item in after_items[:8]:
        # Wrap long items at word boundaries
        item_text = item[:max_item]
        if len(item) > max_item:
            item_lines = wrap_text_bullets(item, max_line_len=max_item)
            item_text = ' '.join(item_lines)[:max_item]
        content.append(f'\\noindent\\textcolor{{ba_green}}{{\\textbf{{$\\bullet$}}}}\\quad {{\\sffamily {item_font} {item_text}}}\\\\[3pt]')
    content.append('\\end{tcolorbox}')
    content.append('\\end{minipage}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
