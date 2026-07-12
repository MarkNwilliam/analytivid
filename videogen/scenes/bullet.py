'''
Scene: Bullet Points
- Adaptive font scaling by item count and text length
- adjustbox overflow protection
- Rich item support (dict with title+desc)
- Predictive logic for AI keys (items, words, points)
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_bullets(slide=None):
    data = slide.get('content', {})

    items = data.get('items') or data.get('bullets') or data.get('words') or data.get('points') or data.get('list') or []
    description = data.get('description') or data.get('text') or data.get('intro', '')

    from .design_system import pick_font, wrap_text_bullets, wrap_text_paragraph, SPACING

    # ── Estimate content density for adaptive sizing ──────────────
    item_count = len(items)
    avg_len = sum(len(str(it)) for it in items) / max(item_count, 1)

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    if description:
        # Wrap description with context-aware wrapping
        desc_lines = wrap_text_paragraph(description, max_line_len=65)
        safe_desc = _escape(' '.join(desc_lines))
        content.append(f'\\parbox{{0.92\\textwidth}}{{\\centering {safe_desc}}}')
        content.append(SPACING['med'])

    # ── Adaptive font sizing ────────────────────────────────────
    total_text_len = sum(len(str(it)) for it in items) + len(description)
    font_size, max_item_len = pick_font(total_text_len, item_count, base_idx=5)
    # Cap max_item_len for bullet readability
    max_item_len = min(max_item_len, 65)

    content.append(f'{{{font_size}')
    content.append('\\begin{itemize}[leftmargin=*, itemsep=2pt, topsep=0pt]')
    for item in items:
        if isinstance(item, dict):
            title = _escape(str(item.get('title') or item.get('name') or item.get('label', '')))
            desc  = str(item.get('desc') or item.get('description', ''))
            # Wrap long descriptions with context-aware wrapping
            if len(desc) > max_item_len:
                desc_lines = wrap_text_bullets(desc, max_line_len=max_item_len)
                desc = ' '.join(desc_lines)
            desc = _escape(desc)[:max_item_len * 2]  # generous limit after wrapping
            if title and desc:
                content.append(f'    \\item \\textbf{{{title}}} --- {desc}')
            elif title:
                content.append(f'    \\item \\textbf{{{title}}}')
            elif desc:
                content.append(f'    \\item {desc}')
        else:
            item_text = str(item)
            # Wrap long items with context-aware wrapping
            if len(item_text) > max_item_len:
                item_lines = wrap_text_bullets(item_text, max_line_len=max_item_len)
                safe_item = _escape(' '.join(item_lines))
            else:
                safe_item = _escape(item_text)
            content.append(f'    \\item {safe_item}')
    content.append('\\end{itemize}')
    content.append('}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
