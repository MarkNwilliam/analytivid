'''
Scene: Definition Card
- Term + definition + example usage
- Adaptive font sizing
- AI predictive keys: term, definition, example, meaning
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_definition_card(slide=None):
    data = slide.get('content', {})
    term = data.get('term') or data.get('name') or data.get('word') or data.get('title', '')
    definition = data.get('definition') or data.get('meaning') or data.get('description') or data.get('text', '')
    example = data.get('example') or data.get('usage') or data.get('sample', '')
    category = data.get('category') or data.get('type') or data.get('domain', '')

    total_len = len(term) + len(definition) + len(example)
    if total_len > 400:
        term_font, def_font, ex_font = '\\Large', '\\small', '\\scriptsize'
        max_def, max_ex = 120, 80
    elif total_len > 250:
        term_font, def_font, ex_font = '\\LARGE', '\\normalsize', '\\footnotesize'
        max_def, max_ex = 160, 100
    else:
        term_font, def_font, ex_font = '\\huge', '\\large', '\\normalsize'
        max_def, max_ex = 250, 150

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{def_term}{RGB}{44, 62, 80}',
        '\\definecolor{def_bg}{RGB}{245, 248, 250}',
        '\\definecolor{def_border}{RGB}{52, 152, 219}',
        '\\definecolor{def_ex}{RGB}{39, 174, 96}',
    ])

    # Category badge
    if category:
        content.append(
            f'\\begin{{tcolorbox}}[colback=def_border!10, colframe=def_border!40, '
            f'arc=12pt, boxrule=0.5pt, left=6pt, right=6pt, top=2pt, bottom=2pt, width=0.4\\textwidth, halign=center]'
        )
        content.append(f'{{\\tiny\\sffamily\\textcolor{{def_border}}{{{_escape(category)[:30]}}}}}')
        content.append('\\end{tcolorbox}')
        content.append('\\vspace{0.2cm}')

    # Main definition card
    content.append(
        '\\begin{tcolorbox}['
        'colback=def_bg, colframe=def_term, arc=10pt, boxrule=2pt, '
        'left=12pt, right=12pt, top=10pt, bottom=10pt, width=0.88\\textwidth]'
    )

    # Term
    content.append(f'{{\\sffamily {term_font}\\textcolor{{def_term}}{{\\textbf{{{_escape(term)[:40]}}}}}}}')
    content.append('\\vspace{0.3cm}')

    # Divider
    content.append('\\noindent\\rule{\\textwidth}{0.5pt}')
    content.append('\\vspace{0.2cm}')

    # Definition
    content.append(f'{{\\sffamily {def_font} {_escape(definition)[:max_def]}}}')

    # Example
    if example:
        content.append('\\vspace{0.25cm}')
        content.append(
            f'{{\\sffamily {ex_font} \\textcolor{{def_ex}}{{\\textbf{{Example:}}}} '
            f'{_escape(example)[:max_ex]}}}'
        )

    content.append('\\end{tcolorbox}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
