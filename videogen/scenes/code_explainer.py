'''
Scene: Code Explainer
- adjustbox overflow protection
- Adaptive font sizing by code line count
- Explanation truncation
- Predictive key support
'''
from typing import Dict, List

def latex_escape_text(text):
    if text is None: return ""
    text = str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}'),
                     ('^','\\textasciicircum{}'),
                     ('\U0001f4a1','\\ding{43} '), ('\u26a0\ufe0f','\\ding{169} '),
                     ('\u2705','\\ding{51} '), ('\u274c','\\ding{55} '),
                     ('\U0001f680','$\\uparrow$'), ('\U0001f4ca','$\\ast$')]:
        text = text.replace(ch, rep)
    return text

def generate_code_explainer(slide=None):
    data = slide.get('content', {})
    language = data.get('language', 'Python')
    if language.lower() in ('shell', 'bash', 'sh'):
        language = 'sh'
    summary = data.get('summary', '')

    snippets = data.get('snippets', [])
    if not snippets and data.get('code'):
        snippets = [{
            'code': data.get('code', ''),
            'explanation': data.get('explanation', ''),
            'highlight_lines': data.get('highlight_lines', ''),
            'label': data.get('label', '')
        }]

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{code_bg}{RGB}{40, 44, 52}',
        '\\definecolor{code_fg}{RGB}{171, 178, 191}',
        '\\definecolor{code_green}{RGB}{152, 195, 121}',
        '\\definecolor{code_blue}{RGB}{97, 175, 239}',
        '\\definecolor{code_purple}{RGB}{198, 120, 221}',
        '\\definecolor{code_orange}{RGB}{209, 154, 102}',
        '\\definecolor{code_red}{RGB}{224, 108, 117}',
        '\\definecolor{explain_bg}{RGB}{236, 253, 245}',
        '\\definecolor{explain_border}{RGB}{16, 185, 129}',
    ])

    for i, snippet in enumerate(snippets):
        code_text = snippet.get('code', '')
        explanation = snippet.get('explanation', '')
        highlight = snippet.get('highlight_lines', '')
        label = snippet.get('label', '')

        line_count = len(code_text.strip().split('\n')) if code_text.strip() else 0
        if line_count > 20:
            font_size = 'tiny'
        elif line_count > 12:
            font_size = 'scriptsize'
        elif line_count > 8:
            font_size = 'footnotesize'
        else:
            font_size = 'scriptsize'

        if label:
            content.append(
                '\\begin{tcolorbox}[colback=code_blue!8, colframe=code_blue, '
                'arc=4pt, boxrule=1pt, left=4pt, right=4pt, top=2pt, bottom=2pt]'
            )
            content.append('\\textbf{\\sffamily\\small ' + latex_escape_text(label)[:40] + '}')
            content.append('\\end{tcolorbox}')
            content.append('\\vspace{-0.15cm}')

        lst_options = [
            f'language={language}',
            f'basicstyle=\\ttfamily\\{font_size}',
            'keywordstyle=\\color{code_blue}\\bfseries',
            'commentstyle=\\color{code_green}\\itshape',
            'stringstyle=\\color{code_orange}',
            'numberstyle=\\tiny\\color{gray}',
            'numbers=left',
            'numbersep=6pt',
            'showstringspaces=false',
            'breaklines=true',
            'frame=single',
            'rulecolor=\\color{gray!30}',
            'backgroundcolor=\\color{code_bg!5}',
            'xleftmargin=0.5cm',
            'framexleftmargin=0.4cm',
        ]

        if highlight:
            lst_options.append('emphstyle=\\color{code_red}\\bfseries,emph={}')

        content.append('\\begin{lstlisting}[' + ', '.join(lst_options) + ']')
        content.append(code_text)
        content.append('\\end{lstlisting}')

        if explanation:
            explanation = latex_escape_text(explanation)[:200]
            content.append('\\vspace{-0.1cm}')
            content.append(
                '\\begin{tcolorbox}[colback=explain_bg, colframe=explain_border, '
                'arc=6pt, boxrule=1.5pt, left=6pt, right=6pt, top=4pt, bottom=4pt, '
                'fontupper=\\sffamily\\small]'
            )
            content.append('\\textcolor{explain_border}{\\textbf{Explanation:}} ' + explanation)
            content.append('\\end{tcolorbox}')

        if i < len(snippets) - 1:
            content.append('\\vspace{0.2cm}')

    if summary:
        summary = latex_escape_text(summary)[:150]
        content.append('\\vspace{0.15cm}')
        content.append(
            '\\begin{tcolorbox}[colback=code_purple!5, colframe=code_purple!60, '
            'arc=4pt, boxrule=1pt, left=6pt, right=6pt, top=3pt, bottom=3pt]'
        )
        content.append('\\textbf{\\sffamily\\small Key Takeaway:} ' + summary)
        content.append('\\end{tcolorbox}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
