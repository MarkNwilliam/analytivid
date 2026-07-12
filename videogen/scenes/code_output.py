'''
Scene: Code + Output
- Code on left, terminal output on right via minipage
- Adaptive font sizing
- AI predictive keys: code, output, script, result, source, terminal
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_code_output(slide=None):
    data = slide.get('content', {})
    code = data.get('code') or data.get('source') or data.get('script', '')
    output = data.get('output') or data.get('result') or data.get('terminal') or data.get('stdout', '')
    language = data.get('language') or data.get('lang') or data.get('syntax', '')
    title = data.get('title') or data.get('heading', '')

    total_len = len(code) + len(output)
    if total_len > 800:
        code_font, out_font = '\\tiny', '\\tiny'
        max_code, max_out = 90, 70
    elif total_len > 500:
        code_font, out_font = '\\scriptsize', '\\scriptsize'
        max_code, max_out = 120, 90
    elif total_len > 250:
        code_font, out_font = '\\footnotesize', '\\footnotesize'
        max_code, max_out = 160, 120
    else:
        code_font, out_font = '\\small', '\\small'
        max_code, max_out = 200, 160

    if isinstance(code, str):
        code_lines = code.split('\n')
    elif isinstance(code, list):
        code_lines = [str(l) for l in code]
    else:
        code_lines = [str(code)]

    if isinstance(output, str):
        out_lines = output.split('\n')
    elif isinstance(output, list):
        out_lines = [str(l) for l in output]
    else:
        out_lines = [str(output)]

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{co_code_bg}{RGB}{30, 30, 30}',
        '\\definecolor{co_out_bg}{RGB}{240, 240, 240}',
        '\\definecolor{co_code_frame}{RGB}{60, 60, 60}',
        '\\definecolor{co_out_frame}{RGB}{180, 180, 180}',
        '\\definecolor{co_code_text}{RGB}{212, 212, 212}',
        '\\definecolor{co_out_text}{RGB}{50, 50, 50}',
        '\\definecolor{co_accent}{RGB}{52, 152, 219}',
    ])

    if title:
        content.append(f'{{\\sffamily\\Large\\textbf{{{_escape(title)[:50]}}}}}')
        content.append('\\vspace{0.3cm}')

    content.append('\\noindent')

    # Code column
    lang_label = _escape(str(language)[:10]) if language else 'Code'
    content.append('\\begin{minipage}[t]{0.48\\textwidth}')
    content.append(
        '\\begin{tcolorbox}['
        'colback=co_code_bg, colframe=co_code_frame, arc=6pt, boxrule=1pt, '
        f'colbacktitle=co_code_frame, coltitle=white, '
        f'title={{\\sffamily\\tiny\\textbf{{{lang_label}}}}}, '
        'left=8pt, right=8pt, top=4pt, bottom=6pt]'
    )
    for i, line in enumerate(code_lines[:30]):
        safe = _escape(line)[:max_code]
        sep = "\\\\" if i < len(code_lines[:30]) - 1 else ""
        content.append(f'{{\\ttfamily\\color{{co_code_text}}{code_font} {safe}}}{sep}')
    content.append('\\end{tcolorbox}')
    content.append('\\end{minipage}')

    content.append('\\hfill')

    # Output column
    content.append('\\begin{minipage}[t]{0.48\\textwidth}')
    content.append(
        '\\begin{tcolorbox}['
        'colback=co_out_bg, colframe=co_out_frame, arc=6pt, boxrule=1pt, '
        'colbacktitle=co_out_frame, coltitle=white, '
        'title={\\sffamily\\tiny\\textbf{Output}}, '
        'left=8pt, right=8pt, top=4pt, bottom=6pt]'
    )
    for i, line in enumerate(out_lines[:30]):
        safe = _escape(line)[:max_out]
        sep = "\\\\" if i < len(out_lines[:30]) - 1 else ""
        content.append(f'{{\\ttfamily\\color{{co_out_text}}{out_font} {safe}}}{sep}')
    content.append('\\end{tcolorbox}')
    content.append('\\end{minipage}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
