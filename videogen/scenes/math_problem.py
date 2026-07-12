'''
Scene: Math Problem
- adjustbox overflow protection
- Adaptive font sizing by step count
- Explanation truncation
- Predictive key support
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    if text.startswith('\\') and len(text) > 1:
        return text
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}'),
                     ('^','\\textasciicircum{}')]:
        text = text.replace(ch, rep)
    return text

def generate_math_problem(slide=None):
    data = slide.get('content', {})
    question = data.get('question') or data.get('problem', '')
    steps = data.get('steps') or data.get('solution', [])
    current_step_index = data.get('highlight_step', -1)

    num_steps = len(steps)

    if num_steps > 8:
        step_font, expl_font, expl_max = '\\small', '\\tiny', 50
    elif num_steps > 5:
        step_font, expl_font, expl_max = '\\footnotesize', '\\scriptsize', 70
    else:
        step_font, expl_font, expl_max = '\\normalsize', '\\small', 100

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{math_green}{RGB}{46, 139, 87}',
        '\\definecolor{math_gold}{RGB}{218, 165, 32}',
        '\\definecolor{slate}{RGB}{44, 62, 80}'
    ])

    if question:
        content.append(
            '\\begin{tcolorbox}[colback=slate!5, colframe=slate, '
            'title=\\textbf{Question}, fonttitle=\\bfseries]'
        )
        content.append(f'  {escape_latex(question)[:120]}')
        content.append('\\end{tcolorbox}')
        content.append('\\vspace{0.3cm}')

    if steps:
        content.append(f'\\begin{{itemize}}[leftmargin=1.5cm, labelsep=0.5cm]')
        for i, step in enumerate(steps):
            expr = step.get('expression') or step.get('math') or step.get('eq', '')
            expl = escape_latex(step.get('explanation') or step.get('text', ''))[:expl_max]

            is_highlighted = (i == current_step_index)
            if is_highlighted:
                prefix = '\\item[\\color{math_green}\\Large\\ding{52}]'
            else:
                prefix = f'\\item[\\textbf{{{i+1}}}.]'

            content.append(prefix)

            math_expr = str(expr)
            if '\\begin{' in math_expr or '\\frac' in math_expr:
                math_expr = f'\\displaystyle {math_expr}'

            content.append(f'\\quad \\({math_expr}\\)')
            if expl:
                content.append(f'\\\\ \\hspace{{0.5cm}}{{{expl_font}\\textcolor{{gray}}{{{expl}}}}}')
            content.append('\\vspace{0.15cm}')

        content.append('\\end{itemize}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
