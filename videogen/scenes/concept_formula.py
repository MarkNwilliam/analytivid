'''
Scene: Concept Formula
- adjustbox overflow protection
- Adaptive font sizing
- Truncation for long descriptions
- Predictive key support
'''
from typing import Dict, List

def latex_escape_text(text):
    if text is None: return ""
    text = str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}'),
                     ('^','\\textasciicircum{}')]:
        text = text.replace(ch, rep)
    return text

def generate_concept_formula(slide=None):
    data = slide.get('content', {})
    formula = data.get('formula', '')
    parts = data.get('parts') or data.get('variables', [])
    analogy = data.get('analogy', '')
    tagline = data.get('tagline', '')

    default_colors = [
        ('52, 152, 219'), ('230, 126, 34'), ('46, 204, 113'),
        ('155, 89, 182'), ('231, 76, 60'), ('241, 196, 15'),
    ]
    color_name_map = {
        'blue': '52, 152, 219', 'orange': '230, 126, 34', 'green': '46, 204, 113',
        'purple': '155, 89, 182', 'red': '231, 76, 60', 'yellow': '241, 196, 15',
        'teal': '26, 188, 156', 'pink': '232, 67, 147',
    }

    # ── Adaptive sizing by part count ──────────────────────────────
    num_parts = len(parts)
    if num_parts > 6:
        formula_font, desc_font = '\\Large', '\\scriptsize'
    elif num_parts > 4:
        formula_font, desc_font = '\\Large', '\\scriptsize'
    else:
        formula_font, desc_font = '\\Huge', '\\scriptsize'

    desc_max = 60 if num_parts > 4 else 80

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    for i, part in enumerate(parts):
        user_color = part.get('color', '')
        rgb = color_name_map.get(user_color, default_colors[i % len(default_colors)])
        content.append(f'\\definecolor{{cpart{i}}}{{RGB}}{{{rgb}}}')

    if tagline:
        tagline = latex_escape_text(tagline)[:100]
        content.append('\\textit{\\sffamily\\large\\color{gray!70} ' + tagline + '}')
        content.append('\\vspace{0.2cm}')

    if formula:
        formula_parts = []
        for i, part in enumerate(parts):
            symbol = latex_escape_text(str(part.get('symbol', '')))[:5]
            formula_parts.append(f'\\textcolor{{cpart{i}}}{{\\textbf{{{symbol}}}}}')

        colored_formula = formula
        for i, part in enumerate(parts):
            symbol = part.get('symbol', '')
            if symbol:
                colored_symbol = f'\\textcolor{{cpart{i}}}{{\\textbf{{{latex_escape_text(str(symbol))[:5]}}}}}'
                colored_formula = colored_formula.replace(symbol, colored_symbol, 1)

        colored_formula = colored_formula.replace('+', '{\\,+\\,}')
        colored_formula = colored_formula.replace('=', '{\\,=\\,}')
        colored_formula = colored_formula.replace('-', '{\\,-\\,}')
        colored_formula = colored_formula.replace('\u00d7', '{\\,\\times\\,}')
        colored_formula = colored_formula.replace('\u00f7', '{\\,\\div\\,}')

        needs_math = any(c in formula for c in ('^', '_', '/', '*', '(', ')'))

        content.append(
            '\\begin{tcolorbox}[colback=gray!3, colframe=gray!40, '
            'arc=12pt, boxrule=2pt, center, width=0.85\\textwidth, '
            'halign=center, valign=center, top=12pt, bottom=12pt]'
        )
        if needs_math:
            content.append(f'{{{formula_font} ${formula}$}}')
        else:
            content.append(f'{{{formula_font}\\sffamily {colored_formula}}}')
        content.append('\\end{tcolorbox}')
        content.append('\\vspace{0.2cm}')

    if parts:
        if num_parts <= 4:
            col_width = round(0.9 / num_parts, 2)
            content.append('\\begin{columns}[T]')
            for i, part in enumerate(parts):
                symbol = latex_escape_text(str(part.get('symbol', '')))[:5]
                meaning = latex_escape_text(str(part.get('meaning', '')))[:20]
                description = latex_escape_text(str(part.get('description', '')))[:desc_max]
                content.append(f'\\column{{{col_width}\\textwidth}}')
                content.append('\\begin{center}')
                content.append(f'{{\\Large\\textcolor{{cpart{i}}}{{\\textbf{{\\sffamily {symbol}}}}}}}')
                content.append('\\\\')
                content.append(f'\\textbf{{\\sffamily\\small {meaning}}}')
                if description:
                    content.append('\\\\[2pt]')
                    content.append(f'{{\\scriptsize\\color{{gray}} {description}}}')
                content.append('\\end{center}')
            content.append('\\end{columns}')
        else:
            content.append('\\begin{itemize}[itemsep=2pt]')
            for i, part in enumerate(parts):
                symbol = latex_escape_text(str(part.get('symbol', '')))[:5]
                meaning = latex_escape_text(str(part.get('meaning', '')))[:25]
                description = latex_escape_text(str(part.get('description', '')))[:desc_max]
                desc_text = f' --- {description}' if description else ''
                content.append(
                    f'\\item \\textcolor{{cpart{i}}}{{\\textbf{{{symbol}}}}} '
                    f'= {meaning}{desc_text}'
                )
            content.append('\\end{itemize}')

    if analogy:
        analogy = latex_escape_text(analogy)[:150]
        content.append('\\vspace{0.2cm}')
        content.append(
            '\\begin{tcolorbox}[colback=yellow!5, colframe=orange!60, '
            'arc=6pt, boxrule=1.5pt, left=8pt, right=8pt, top=4pt, bottom=4pt, '
            'fontupper=\\sffamily\\small]'
        )
        content.append('\\textcolor{orange!80}{\\textbf{Real-Life Analogy:}} ' + analogy)
        content.append('\\end{tcolorbox}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
