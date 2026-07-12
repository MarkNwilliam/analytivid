'''
Scene: Key Takeaways / Summary
- Bullet-style recap with numbered highlights
- Adaptive font sizing
- AI predictive keys: takeaways, summary, points, highlights
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_key_takeaways(slide=None):
    data = slide.get('content', {})
    title = data.get('title') or data.get('heading') or data.get('name', 'Key Takeaways')
    takeaways = (data.get('takeaways') or data.get('summary') or data.get('points')
                 or data.get('highlights') or data.get('items') or data.get('bullets', []))

    from .design_system import wrap_text_bullets, SPACING

    num = len(takeaways)
    total_len = sum(len(str(t)) for t in takeaways)

    if num > 8 or total_len > 500:
        t_font, num_font = '\\small', '\\Large'
        max_tk = 60
    elif num > 5 or total_len > 300:
        t_font, num_font = '\\normalsize', '\\LARGE'
        max_tk = 70
    else:
        t_font, num_font = '\\large', '\\huge'
        max_tk = 80

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{tk_accent}{RGB}{41, 128, 185}',
        '\\definecolor{tk_bg}{RGB}{236, 240, 241}',
    ])

    # Title — wrap if too long
    title_safe = _escape(title)[:50]
    if len(title) > 35:
        title_lines = wrap_text_bullets(title, max_line_len=35)
        title_safe = _escape(' '.join(title_lines))[:50]
    content.append(f'{{\\sffamily\\Large\\textcolor{{tk_accent}}{{\\textbf{{{title_safe}}}}}}}')
    content.append(SPACING['large'])

    # Takeaways as numbered cards — wrap long text with context-aware wrapping
    for i, tk in enumerate(takeaways[:10]):
        tk_str = str(tk)
        if len(tk_str) > max_tk:
            tk_lines = wrap_text_bullets(tk_str, max_line_len=max_tk)
            safe = _escape(' '.join(tk_lines))
        else:
            safe = _escape(tk_str)
        content.append(
            f'\\begin{{tcolorbox}}[colback=tk_bg, colframe=tk_accent!40, '
            f'arc=6pt, boxrule=1pt, left=8pt, right=8pt, top=3pt, bottom=3pt, '
            f'coltitle=white, colbacktitle=tk_accent]'
        )
        content.append(
            f'\\textbf{{\\color{{white}}{i+1}}}\\quad '
            f'{{\\sffamily {t_font} {safe}}}'
        )
        content.append('\\end{tcolorbox}')
        if i < min(num, 10) - 1:
            content.append(SPACING['small'])

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
