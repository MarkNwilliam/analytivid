# Source Generated with Decompyle++
# File: consort_flowchart.cpython-312.pyc (Python 3.12)

'''
Scene 14: CONSORT Flowchart
Template-based clinical trial participant flow diagram.
'''
from typing import Dict, List, Any

def format_text(text = None):
    '''Convert newlines to LaTeX line breaks and handle indentation'''
    if not text:
        return ''
    lines = text.split('\n')
    formatted = []
    for line in lines:
        spaces = len(line) - len(line.lstrip())
        prefix = ''
        if spaces >= 4:
            prefix = '\\\\hh '
        elif spaces >= 2:
            prefix = '\\\\h '
        formatted.append(prefix + line.lstrip())
    return ' \\\\\\\\ '.join(formatted)


def generate_consort_flowchart(slide = None):
    '''Generate CONSORT Flowchart scene.'''
    data = slide.get('content', { })
    enrollment = data.get('enrollment', { })
    groups = data.get('groups', { })
    allocation = data.get('allocation', { })
    followup = data.get('followup', { })
    analysis = data.get('analysis', { })
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\newcommand*{\\h}{\\hspace{5pt}}')
    content.append('\\newcommand*{\\hh}{\\h\\h}')
    content.append('\\begin{tikzpicture}[auto,')
    content.append('  font=\\sffamily\\footnotesize,')
    content.append('  block_center/.style ={rectangle, draw=black, thick, fill=white, text width=8em, text centered, minimum height=4em},')
    content.append('  block_left/.style ={rectangle, draw=black, thick, fill=white, text width=16em, text ragged, minimum height=4em, inner sep=6pt},')
    content.append('  block_noborder/.style ={rectangle, draw=none, thick, fill=none, text width=18em, text centered, minimum height=1em},')
    content.append('  block_assign/.style ={rectangle, draw=black, thick, fill=white, text width=18em, text ragged, minimum height=3em, inner sep=6pt},')
    content.append('  block_lost/.style ={rectangle, draw=black, thick, fill=white, text width=16em, text ragged, minimum height=3em, inner sep=6pt},')
    content.append("  line/.style ={draw, thick, -latex', shorten >=0pt}]")
    content.append('    \\matrix [column sep=5mm,row sep=3mm] {')
    content.append('      % enrollment - row 1')
    content.append(f'''      \\node [block_center] (referred) {{{enrollment.get('referred', '')}}};''')
    content.append(f'''      & \\node [block_left] (excluded1) {{{format_text(enrollment.get('excluded1', ''))}}}; \\\\''')
    content.append('      % enrollment - row 2')
    content.append(f'''      \\node [block_center] (assessment) {{{enrollment.get('assessment', '')}}};''')
    content.append(f'''      & \\node [block_left] (excluded2) {{{format_text(enrollment.get('excluded2', ''))}}}; \\\\''')
    content.append('      % enrollment - row 3')
    content.append(f'''      \\node [block_center] (random) {{{enrollment.get('randomized', '')}}};''')
    content.append('      & \\\\')
    content.append('      % follow-up - row 4')
    content.append(f'''      \\node [block_noborder] (i) {{{groups.get('intervention', '')}}};''')
    content.append(f'''      & \\node [block_noborder] (wlc) {{{groups.get('control', '')}}}; \\\\''')
    content.append('      % follow-up - row 5')
    content.append(f'''      \\node [block_assign] (i_T0) {{{format_text(allocation.get('intervention', ''))}}};''')
    content.append(f'''      & \\node [block_assign] (wlc_T0) {{{format_text(allocation.get('control', ''))}}}; \\\\''')
    content.append('      % follow-up - row 6')
    content.append(f'''      \\node [block_lost] (i_T3) {{{format_text(followup.get('intervention_post', ''))}}};''')
    content.append(f'''      & \\node [block_lost] (wlc_T3) {{{format_text(followup.get('control_post', ''))}}}; \\\\''')
    content.append('      % follow-up - row 7')
    content.append(f'''      & \\node [block_assign] (wlc_T36) {{{format_text(followup.get('control_allocated', ''))}}}; \\\\''')
    content.append('      % follow-up - row 8')
    content.append(f'''      \\node [block_lost] (i_T6) {{{format_text(followup.get('intervention_3mo', ''))}}};''')
    content.append(f'''      & \\node [block_lost] (wlc_T6) {{{format_text(followup.get('control_post_intervention', ''))}}}; \\\\''')
    content.append('      % follow-up - row 9')
    content.append(f'''      & \\node [block_lost] (wlc_T9) {{{format_text(followup.get('control_3mo', ''))}}}; \\\\''')
    content.append('      % analysis - row 10')
    content.append(f'''      \\node [block_assign] (i_ana) {{{analysis.get('intervention', '')}}};''')
    content.append(f'''      & \\node [block_assign] (wlc_ana) {{{analysis.get('control', '')}}}; \\\\''')
    content.append('    };% end matrix')
    content.append('    \\begin{scope}[every path/.style=line]')
    content.append('      % paths for enrollment rows')
    content.append('      \\path (referred)   -- (excluded1);')
    content.append('      \\path (referred)   -- (assessment);')
    content.append('      \\path (assessment) -- (excluded2);')
    content.append('      \\path (assessment) -- (random);')
    content.append('      \\path (random)     -- (i);')
    content.append('      \\path (random)     -| (wlc);')
    content.append('      % paths for i-group follow-up rows')
    content.append('      \\path (i)          -- (i_T0);')
    content.append('      \\path (i_T0)       -- (i_T3);')
    content.append('      \\path (i_T3)       -- (i_T6);')
    content.append('      \\path (i_T6)       -- (i_ana);')
    content.append('      % paths for wlc-group follow-up rows')
    content.append('      \\path (wlc)        -- (wlc_T0);')
    content.append('      \\path (wlc_T0)     -- (wlc_T3);')
    content.append('      \\path (wlc_T3)     -- (wlc_T36);')
    content.append('      \\path (wlc_T36)    -- (wlc_T6);')
    content.append('      \\path (wlc_T6)     -- (wlc_T9);')
    content.append('      \\path (wlc_T9)     -- (wlc_ana);')
    content.append('    \\end{scope}')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

