'''
Scene: Intercept Flow
A highly specific data flow diagram featuring two dashed containers with vertical nodes, 
horizontal connections, an intercepting vertical arrow, and a bottom feedback loop.
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = {'&': '\\&', '%': '\\%', '$': '\\$', '#': '\\#', '_': '\\_', '{': '\\{', '}': '\\}'}
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text

def generate_intercept_flow(slide=None):
    '''Generate the complex intercept flow diagram scene.'''
    data = slide.get('content', {})
    
    # Extract labels from data with defaults
    l_top = escape_latex(data.get('l_top', 'Top L'))
    l_bot = escape_latex(data.get('l_bot', 'Bot L'))
    r_top = escape_latex(data.get('r_top', 'Top R'))
    r_bot = escape_latex(data.get('r_bot', 'Bot R'))
    
    title_l = escape_latex(data.get('title_l', 'Container A'))
    title_r = escape_latex(data.get('title_r', 'Container B'))
    
    label_int = escape_latex(data.get('label_int', 'internal'))
    label_top = escape_latex(data.get('label_top', ''))
    label_bot = escape_latex(data.get('label_bot', ''))
    label_intercept = escape_latex(data.get('label_intercept', 'intercept'))
    label_feedback = escape_latex(data.get('label_feedback', 'feedback'))
    
    content = []
    
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[node distance=2.5cm and 4.5cm, >=stealth, thick,')
    content.append('    box/.style={rectangle, draw, fill=blue!10, minimum width=2.5cm, minimum height=1cm, align=center, font=\\sffamily},')
    content.append('    container/.style={draw, dashed, inner sep=0.5cm, rounded corners=10pt, fill=gray!5}')
    content.append('  ]')
    
    # 1. Left Container Nodes
    content.append(f'  \\node[box] (lt) {{{l_top}}};')
    content.append(f'  \\node[box, below=of lt] (lb) {{{l_bot}}};')
    content.append(f'  \\node[container, fit=(lt) (lb)] (contL) {{}};')
    content.append(f'  \\node[anchor=south, font=\\bfseries\\sffamily] at (contL.north) {{{title_l}}};')
    
    # 2. Right Container Nodes
    content.append(f'  \\node[box, right=of lt] (rt) {{{r_top}}};')
    content.append(f'  \\node[box, below=of rt] (rb) {{{r_bot}}};')
    content.append(f'  \\node[container, fit=(rt) (rb)] (contR) {{}};')
    content.append(f'  \\node[anchor=south, font=\\bfseries\\sffamily] at (contR.north) {{{title_r}}};')
    
    # 3. Internal Arrows
    content.append(f'  \\draw[->] (lt) -- node[left, font=\\small] {{{label_int}}} (lb);')
    content.append(f'  \\draw[->] (rt) -- node[right, font=\\small] {{{label_int}}} (rb);')
    
    # 4. Horizontal Connections
    content.append(f'  \\draw[->] (lt) -- node[above, font=\\small, name=connTop] {{{label_top}}} (rt);')
    content.append(f'  \\draw[->] (lb) -- node[below, font=\\small, name=connBot] {{{label_bot}}} (rb);')
    
    # 5. Intercept Arrow (Dashed, Vertical from Midpoint to Midpoint)
    # We use name=connTop and name=connBot to get the midpoints easily or use calc
    content.append(f'  \\draw[dashed, ->] (connTop.center) -- node[right, font=\\small] {{{label_intercept}}} (connBot.center);')
    
    # 6. Feedback Arrow (Dashed, Bottom-Right to Top-Left, Routing Under)
    # Route: rb.south -> down -> left -> up -> lt.west
    content.append('  \\draw[dashed, ->, rounded corners=15pt] (rb.south) -- ++(0,-1.5cm) -- ([yshift=-1.5cm]lb.south) -- ++(-2.5cm, 0) |- node[near end, left, font=\\small] {' + label_feedback + '} (lt.west);')
    
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    
    return content
