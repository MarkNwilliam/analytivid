'''
Scene 18: Financial Markets Diagram
Replicates the "Financial Markets and Institutions" diagram style.
'''
from typing import Dict, List, Any

def latex_escape(text = None):
    '''Escape special LaTeX characters.'''
    if text is None: return ""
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

def generate_financial_markets(slide = None):
    '''Generate Financial Markets scene.'''
    data = slide.get('content', { })
    lender = latex_escape(data.get('lender', 'Lender'))
    borrower = latex_escape(data.get('borrower', 'Borrower'))
    market = latex_escape(data.get('market', 'Market'))
    inter = latex_escape(data.get('intermediaries', 'Intermediaries'))
    direct = latex_escape(data.get('direct_label', 'Direct'))
    
    content = [
        '\\begin{center}',
        '\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}',
        '\\begin{tikzpicture}[node distance=1cm, auto, >=stealth\']',
        '  \\tikzset{',
        '    punkt/.style={',
        '           rectangle,',
        '           rounded corners,',
        '           draw=black, very thick,',
        '           text width=6.5em,',
        '           minimum height=2em,',
        '           text centered},',
        '    pil/.style={',
        '           ->,',
        '           thick,',
        '           shorten <=2pt,',
        '           shorten >=2pt,}',
        '  }',
        f'  \\node[punkt] (market) {{{market}}};',
        f'  \\node[punkt, inner sep=5pt, below=1.5cm of market] (formidler) {{{inter}}};',
        '  \\node[above=2cm of market] (dummy) {};',
        f'  \\node[right=3cm of dummy, punkt] (t) {{{borrower}}};',
        f'  \\node[left=3cm of dummy, punkt] (g) {{{lender}}};',
        '',
        '  \\draw[pil, bend left=45] (t.south) to (market.east);',
        '  \\draw[pil, bend left=45] (t.south) to (formidler.east);',
        '  \\draw[pil, bend right=45] (g.south) to (market.west);',
        '  \\draw[pil, bend right=45] (g.south) to (formidler.west);',
        f'  \\draw[pil, <->, bend left=30] (g.north) to node[above] {{{direct}}} (t.north);',
        '',
        '\\end{tikzpicture}',
        '\\end{adjustbox}',
        '\\end{center}'
    ]
    return content
