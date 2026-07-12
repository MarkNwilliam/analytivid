'''
Scene: Quote Callout / Important Note
- Quote with attribution, or callout box
- Adaptive font sizing
- AI predictive keys: quote, author, source, text, note, callout
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_quote_callout(slide=None):
    data = slide.get('content', {})
    text = data.get('quote') or data.get('text') or data.get('content') or data.get('note') or data.get('callout', '')
    author = data.get('author') or data.get('speaker') or data.get('source', '')
    source = data.get('source') or data.get('book') or data.get('reference', '')

    total_len = len(text) + len(author)
    if total_len > 400:
        q_font, a_font = '\\small', '\\scriptsize'
        max_q = 200
    elif total_len > 250:
        q_font, a_font = '\\normalsize', '\\footnotesize'
        max_q = 300
    else:
        q_font, a_font = '\\large', '\\normalsize'
        max_q = 400

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{qc_accent}{RGB}{142, 68, 173}',
        '\\definecolor{qc_bg}{RGB}{245, 241, 249}',
        '\\definecolor{qc_bar}{RGB}{142, 68, 173}',
    ])

    content.append(
        '\\begin{tcolorbox}['
        'colback=qc_bg, colframe=qc_accent!30, arc=10pt, boxrule=2pt, '
        'left=16pt, right=16pt, top=14pt, bottom=14pt, '
        'width=0.85\\textwidth, halign=center]'
    )

    # Left accent bar (via overlay)
    content.append('\\vspace{-0.2cm}')

    # Quote mark
    content.append('{\\sffamily\\Huge\\textcolor{qc_accent!40}{``}}')

    # Quote text
    content.append('\\\\[2pt]')
    content.append(f'{{\\sffamily {q_font}\\textit{{{_escape(text)[:max_q]}}}}}')
    content.append('\\\\[2pt]')

    # Closing quote
    content.append('{\\sffamily\\Huge\\textcolor{qc_accent!40}{\'\'}}')

    # Attribution
    if author:
        content.append('\\\\[6pt]')
        content.append(f'{{\\sffamily {a_font}\\textbf{{--- {_escape(author)[:60]}}}}}')
    if source and source != author:
        content.append('\\\\[2pt]')
        content.append(f'{{\\sffamily {a_font}\\textcolor{{qc_accent}}{{{_escape(source)[:60]}}}}}')

    content.append('\\end{tcolorbox}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
