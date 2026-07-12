'''
Scene: Full Mindmap
- adjustbox overflow protection
- Label truncation for long branch names
- Adaptive font sizing by child count
- Predictive key support
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_full_mindmap(slide=None):
    data = slide.get('content', {})
    root = escape_latex(str(
        data.get('root') or data.get('central_node') or data.get('title') or data.get('name', 'Central Concept')
    ))[:40]
    children = data.get('children') or data.get('branches') or data.get('nodes', [])

    child_count = len(children)
    if child_count > 8:
        font_cmd, level2_font = '\\small', '\\tiny'
        max_label = 20
    elif child_count > 5:
        font_cmd, level2_font = '\\normalsize', '\\scriptsize'
        max_label = 25
    else:
        font_cmd, level2_font = '\\normalsize', '\\small'
        max_label = 30

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[')
    content.append('  mindmap,')
    content.append('  grow cyclic,')
    content.append('  text=white,')
    content.append('  concept color=blue!60!black,')
    content.append('  nodes={concept},')
    content.append('  every child/.style={concept color},')
    content.append(f'  root/.append style={{font={font_cmd}\\sffamily\\bfseries, inner sep=0pt, minimum size=3cm}},')
    content.append(f'  level 1 concept/.append style={{font={font_cmd}\\sffamily, sibling angle=360/\\the\\numexpr\\tikznumberofchildren\\relax, level distance=4cm}},')
    content.append(f'  level 2 concept/.append style={{font={level2_font}\\sffamily, sibling angle=45, level distance=2.5cm}}')
    content.append(']')

    colors = ['red!70!black', 'green!60!black', 'orange!80!black',
              'purple!70!black', 'teal!70!black', 'brown!70!black',
              'blue!60!black', 'magenta!70!black']

    children_latex = ''
    for i, child in enumerate(children):
        child_text = escape_latex(str(
            child.get('text') or child.get('name') or child.get('label', f'Branch {i+1}')
        ))[:max_label]
        child_color = child.get('color', colors[i % len(colors)])
        grandchildren = child.get('grandchildren') or child.get('children') or child.get('sub_branches', [])

        children_latex += f'  child [concept color={child_color}] {{\n'
        children_latex += f'    node {{{child_text}}}\n'
        for grandchild in grandchildren:
            if isinstance(grandchild, dict):
                gc_text = escape_latex(str(
                    grandchild.get('text') or grandchild.get('name') or grandchild.get('label', '')
                ))[:20]
            else:
                gc_text = escape_latex(str(grandchild))[:20]
            if gc_text:
                children_latex += f'    child {{ node {{{gc_text}}} }}\n'
        children_latex += '  }\n'

    content.append(f'\\node [root] {{{root}}}''')
    content.append(children_latex + ';')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
