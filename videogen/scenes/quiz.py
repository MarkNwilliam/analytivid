'''
Scene: Quiz / Assessment
- Multiple choice, true/false, fill-in-the-blank
- Adaptive font sizing
- AI predictive keys: question, options, answer, type
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_quiz(slide=None):
    data = slide.get('content', {})
    question = data.get('question') or data.get('text') or data.get('prompt', '')
    quiz_type = data.get('type') or data.get('quiz_type', 'multiple_choice')
    options = data.get('options') or data.get('choices') or data.get('answers', [])
    answer = data.get('answer') or data.get('correct') or data.get('solution', '')
    explanation = data.get('explanation') or data.get('hint') or data.get('feedback', '')

    num_options = len(options)
    total_len = len(question) + sum(len(str(o)) for o in options) + len(explanation)

    if total_len > 400:
        q_font, o_font, e_font = '\\small', '\\footnotesize', '\\tiny'
        max_opt = 50
    elif total_len > 250:
        q_font, o_font, e_font = '\\normalsize', '\\small', '\\scriptsize'
        max_opt = 60
    else:
        q_font, o_font, e_font = '\\large', '\\normalsize', '\\small'
        max_opt = 80

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{quiz_bg}{RGB}{240, 248, 255}',
        '\\definecolor{quiz_border}{RGB}{52, 152, 219}',
        '\\definecolor{quiz_correct}{RGB}{39, 174, 96}',
        '\\definecolor{quiz_accent}{RGB}{142, 68, 173}',
    ])

    if quiz_type == 'true_false':
        content.append(f'\\begin{{tcolorbox}}[colback=quiz_bg, colframe=quiz_border, arc=8pt, boxrule=1.5pt]')
        content.append(f'{{\\sffamily {q_font} \\textbf{{{_escape(question)[:150]}}}}}')
        content.append('\\vspace{0.3cm}')
        content.append(f'{{\\sffamily {o_font} \\textbf{{A)}} True \\qquad \\textbf{{B)}} False}}')
        content.append('\\end{tcolorbox}')
    elif quiz_type == 'fill_blank':
        content.append(f'\\begin{{tcolorbox}}[colback=quiz_bg, colframe=quiz_border, arc=8pt, boxrule=1.5pt]')
        content.append(f'{{\\sffamily {q_font} \\textbf{{{_escape(question)[:150]}}}}}')
        content.append('\\vspace{0.3cm}')
        if answer:
            content.append(f'{{\\sffamily {o_font} \\textcolor{{quiz_accent}}{{\\textbf{{Answer:}}}} {_escape(str(answer))[:60]}}}')
        content.append('\\end{tcolorbox}')
    else:
        # Multiple choice
        labels = ['A', 'B', 'C', 'D', 'E', 'F']
        content.append(f'\\begin{{tcolorbox}}[colback=quiz_bg, colframe=quiz_border, arc=8pt, boxrule=1.5pt]')
        content.append(f'{{\\sffamily {q_font} \\textbf{{{_escape(question)[:150]}}}}}')
        content.append('\\vspace{0.3cm}')
        for i, opt in enumerate(options[:6]):
            label = labels[i]
            safe_opt = _escape(str(opt))[:max_opt]
            is_answer = (str(opt) == str(answer) or str(i) == str(answer) or label == str(answer))
            if is_answer:
                content.append(f'{{\\sffamily {o_font} \\textbf{{\\textcolor{{quiz_correct}}{{\\textbf{{{label})}}}}}} {safe_opt}}}')
            else:
                content.append(f'{{\\sffamily {o_font} \\textbf{{{label})}} {safe_opt}}}')
            if i < len(options) - 1:
                content.append('\\\\[4pt]')
        content.append('\\end{tcolorbox}')

    if explanation:
        content.append('\\vspace{0.2cm}')
        content.append(
            f'\\begin{{tcolorbox}}[colback=quiz_correct!5, colframe=quiz_correct!50, '
            f'arc=6pt, boxrule=1pt, left=6pt, right=6pt]'
        )
        content.append(f'{{\\sffamily {e_font} \\textcolor{{quiz_correct}}{{\\textbf{{Explanation:}}}} {_escape(explanation)[:200]}}}')
        content.append('\\end{tcolorbox}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
