'''
Scene: Math Scene Explainer
- adjustbox overflow protection
- Adaptive font sizing by equation count
- Explanation truncation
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

def generate_math(slide=None):
    data = slide.get('content', {})
    equations = data.get('equations') or data.get('steps', [])
    explanation = data.get('explanation') or data.get('text', '')

    from .design_system import pick_font, FONT_SIZES

    num_eq = len(equations)
    total_eq_len = sum(len(str(eq)) for eq in equations) + len(explanation)

    font_cmd, eq_max = pick_font(total_eq_len, num_eq, base_idx=5)
    # Explanation font is one step smaller
    if font_cmd in FONT_SIZES:
        expl_idx = min(FONT_SIZES.index(font_cmd) + 2, len(FONT_SIZES) - 1)
        expl_font = FONT_SIZES[expl_idx]
    else:
        expl_font = '\\small'

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append(f'{{{font_cmd}')
    content.append('\\begin{align*}')
    for eq in equations:
        eq_str = str(eq)[:eq_max]
        content.append(f'    {eq_str} \\\\')
    content.append('\\end{align*}')
    if explanation:
        explanation = escape_latex(explanation)[:200]
        content.append('\\vspace{0.2cm}')
        content.append(f'{{{expl_font} {explanation}}}')
    content.append('}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
