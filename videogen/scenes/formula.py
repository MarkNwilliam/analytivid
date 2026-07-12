'''
Scene: Formula Explainer
- adjustbox overflow protection
- Adaptive font sizing by formula count
- Description truncation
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

def generate_formula(slide=None):
    data = slide.get('content', {})
    formulas = data.get('formulas') or data.get('expressions') or data.get('equations', [])

    if not formulas:
        return ['\\begin{center}', '\\textit{No formulas provided.}', '\\end{center}']

    from .design_system import pick_font, FONT_SIZES

    num_formulas = len(formulas)
    total_desc_len = sum(len(str(f.get('description', ''))) for f in formulas if isinstance(f, dict))

    font_cmd, _ = pick_font(total_desc_len, num_formulas, base_idx=5)
    # Description font is one step smaller than main font
    if font_cmd in FONT_SIZES:
        desc_idx = min(FONT_SIZES.index(font_cmd) + 2, len(FONT_SIZES) - 1)
        desc_font = FONT_SIZES[desc_idx]
    else:
        desc_font = '\\small'
    desc_max = 120 if 'tiny' in desc_font else 100 if 'script' in desc_font else 150 if 'foot' in desc_font else 200

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append(f'{{{font_cmd}')

    for formula in formulas:
        if isinstance(formula, dict):
            label = formula.get('label') or formula.get('name', '')
            eq = formula.get('equation') or formula.get('formula') or formula.get('expr', '')
            desc = formula.get('description') or formula.get('text', '')

            if label:
                content.append(f'\\textbf{{{escape_latex(label)}}}')
                content.append('\\vspace{0.15cm}')
            if eq:
                content.append(f'\\[{escape_latex(eq)}\\]')
                content.append('\\vspace{0.1cm}')
            if desc:
                desc = desc[:desc_max] + ('...' if len(desc) > desc_max else '')
                content.append(f'{{{desc_font} {escape_latex(desc)}}}')
            content.append('\\vspace{0.4cm}')
        else:
            content.append(f'\\[{escape_latex(str(formula))}\\]')
            content.append('\\vspace{0.3cm}')

    content.append('}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
