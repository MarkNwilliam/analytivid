"""
Scene 22: Selection Flowchart
Matrix-based decision flowchart based on Stefan Kottwitz's template.
Useful for selection logic (e.g., choosing a LaTeX environment).
"""
from typing import Dict, List, Any

def latex_escape(text: str = None) -> str:
    '''Escape special LaTeX characters while preserving commands.'''
    if text is None:
        return ''
    
    replacements = {
        '&': '\\&',
        '%': '\\%',
        '$': '\\$',
        '#': '\\#',
        '_': '\\_',
        '{': '\\{',
        '}': '\\}',
        '~': '\\textasciitilde{}',
        '^': '\\textasciicircum{}'
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text

def generate_selection_flowchart(slide = None):
    '''Generate selection flowchart scene.'''
    data = slide.get('content', { })
    root_text = latex_escape(data.get('root', 'Start'))
    rows = data.get('rows', [])
    final_decision = data.get('final_decision', { })
    
    content = [
        '\\begin{center}',
        '\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}',
        '\\begin{tikzpicture}[-latex]',
        '  \\tikzset{',
        '    treenode/.style = {shape=rectangle, rounded corners, draw, anchor=center, text width=6em, align=center, top color=white, bottom color=blue!20, inner sep=1ex},',
        '    decision/.style = {treenode, diamond, inner sep=0pt},',
        '    root/.style     = {treenode, font=\\Large, bottom color=red!30},',
        '    env/.style      = {treenode, font=\\ttfamily\\small},',
        '    finish/.style   = {root, bottom color=green!40},',
        '    dummy/.style    = {circle,draw}',
        '  }',
        '  \\newcommand{\\yes}{edge node [above] {yes}}',
        '  \\newcommand{\\no}{edge  node [left]  {no}}',
        '  \\matrix (chart)',
        '    [',
        '      matrix of nodes,',
        '      column sep      = 3em,',
        '      row sep         = 5ex,',
        '      column 1/.style = {nodes={decision}},',
        '      column 2/.style = {nodes={env}}',
        '    ]',
        '    {',
    ]
    
    matrix_rows = [f'      |[root]| {root_text} & \\\\']
    for row in rows:
        q = latex_escape(row.get('question', ''))
        a = latex_escape(row.get('answer', ''))
        matrix_rows.append(f'      {q} & {a} \\\\')
    
    if final_decision:
        final_q = latex_escape(final_decision.get('question', ''))
        no_action = latex_escape(final_decision.get('no_action', ''))
        yes_action = latex_escape(final_decision.get('yes_action', ''))
        matrix_rows.append(f'      & & |[decision]| {final_q} \\\\')
        matrix_rows.append(f'      & & |[treenode]| {no_action} & |[finish]| {yes_action} \\\\')
    
    content.append('\n'.join(matrix_rows))
    content.append('    };')
    content.append('  \\draw')
    
    # Draw connections
    num_rows = len(rows)
    for i in range(1, num_rows + 1):
        content.append(f'    (chart-{i}-1) \\no (chart-{i+1}-1)')
        content.append(f'    (chart-{i+1}-1) \\yes (chart-{i+1}-2)')
    
    if final_decision:
        total_rows = num_rows + 1
        content.append(f'    (chart-{total_rows}-1) -- (chart-{total_rows+1}-3)')
        content.append(f'    (chart-{total_rows+1}-3) \\no (chart-{total_rows+2}-3)')
        content.append(f'    (chart-{total_rows+1}-3) \\yes (chart-{total_rows+2}-4)')
        
    content.append('  ;')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    
    return content
