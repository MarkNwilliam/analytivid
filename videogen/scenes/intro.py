'''
Scene: Introduction
- adjustbox overflow protection
- Adaptive font sizing by text length
- Long subtitle/description truncation
- Predictive key support
'''
from typing import Dict, List

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_intro(slide=None):
    data = slide.get('content', {})
    title = str(data.get('title') or data.get('name') or '')
    subtitle = str(data.get('subtitle') or data.get('tagline') or '')
    description = str(data.get('description') or data.get('text') or data.get('body', ''))

    from .design_system import pick_font, wrap_text_title, wrap_text_paragraph, SPACING
    total_len = len(title) + len(subtitle) + len(description)

    # ── Adaptive font sizes (scale down before truncating) ─────────
    if total_len > 400:
        title_font, _, _ = pick_font(len(title), 1, base_idx=3)
        sub_font, max_sub = pick_font(len(subtitle), 1, base_idx=5)
        desc_font, max_desc = pick_font(len(description), 1, base_idx=6)
    elif total_len > 250:
        title_font = '\\Huge'
        sub_font, max_sub = '\\Large', 120
        desc_font, max_desc = '\\normalsize', 250
    else:
        title_font = '\\Huge'
        sub_font, max_sub = '\\Large', 150
        desc_font, max_desc = '\\normalsize', 300

    # ── Wrap text at word boundaries instead of hard truncating ─────
    if len(title) > 60:
        title_lines = wrap_text_title(title, max_line_len=60)
        title = ' '.join(title_lines)[:80]
    else:
        title = title[:80]
    if len(subtitle) > max_sub:
        sub_lines = wrap_text_paragraph(subtitle, max_line_len=max_sub)
        subtitle = ' '.join(sub_lines)[:max_sub]
    else:
        subtitle = subtitle[:max_sub]
    if len(description) > max_desc:
        desc_lines = wrap_text_paragraph(description, max_line_len=max_desc)
        description = ' '.join(desc_lines)[:max_desc]
    else:
        description = description[:max_desc]

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append(f'\\vspace{{0.5cm}}')
    if title:
        content.append(f'{title_font} \\textcolor{{primary}}{{{escape_latex(title)}}}\\\\')
    if subtitle:
        content.append(SPACING['large'])
        content.append(f'{sub_font} {escape_latex(subtitle)}\\\\')
    if description:
        content.append(SPACING['large'])
        content.append(f'{desc_font} {escape_latex(description)}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
