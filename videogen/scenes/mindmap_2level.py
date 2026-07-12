'''
Scene: 2-Level Mind Map
- adjustbox overflow protection
- Adaptive font sizing by node count
- Label truncation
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

def generate_2level_mindmap(slide=None):
    data = slide.get('content', {})
    root = escape_latex(str(data.get('root') or data.get('title') or data.get('name', 'Topic')))[:30]

    branches = []
    if 'branches' in data:
        for b in data['branches']:
            branches.append({
                "name": b.get('name', 'Branch'),
                "subs": b.get('subs') or b.get('items') or b.get('children', [])
            })
    elif 'child' in data:
        branches.append({
            "name": data.get('child', 'Details'),
            "subs": data.get('grandchildren', [])
        })
    elif 'items' in data:
        branches.append({
            "name": "Details",
            "subs": data.get('items', [])
        })

    num_branches = len(branches)
    total_leaf_nodes = sum(len(b['subs']) for b in branches)
    total_nodes = 1 + num_branches + total_leaf_nodes

    if total_nodes > 20:
        scale, r_size, l1_size, l2_size = 0.35, '2.0cm', '1.4cm', '1.0cm'
        r_font, l1_font, l2_font = '\\normalsize', '\\scriptsize', '\\tiny'
        max_sub_len = 12
    elif total_nodes > 12:
        scale, r_size, l1_size, l2_size = 0.45, '2.2cm', '1.6cm', '1.2cm'
        r_font, l1_font, l2_font = '\\large', '\\small', '\\tiny'
        max_sub_len = 15
    elif total_nodes > 8:
        scale, r_size, l1_size, l2_size = 0.55, '2.5cm', '1.8cm', '1.4cm'
        r_font, l1_font, l2_font = '\\Large', '\\normalsize', '\\small'
        max_sub_len = 18
    else:
        scale, r_size, l1_size, l2_size = 0.7, '2.8cm', '2.0cm', '1.6cm'
        r_font, l1_font, l2_font = '\\huge', '\\Large', '\\normalsize'
        max_sub_len = 22

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[')
    content.append(f'  scale={scale}, transform shape, mindmap, text=white,')
    content.append(f'  root/.style={{concept, concept color=blue!60, font={r_font}\\sffamily\\bfseries, minimum size={r_size}}},')
    content.append(
        f'  level 1 concept/.append style={{concept color=blue!40, font={l1_font}\\sffamily\\bfseries, '
        f'minimum size={l1_size}, sibling angle={360 // max(1, num_branches)}}},'
    )
    content.append(
        f'  level 2 concept/.append style={{concept color=blue!20, text=black, '
        f'font={l2_font}\\sffamily, minimum size={l2_size}, text width=2.2cm, align=center}}'
    )
    content.append(']')
    content.append('')
    content.append(f'\\node [root] {{{root}}} [clockwise from=0]')

    for b in branches:
        branch_name = escape_latex(str(b['name']))[:20]
        subs = b['subs']
        num_subs = len(subs)
        sub_angle = 120 // max(1, num_subs) if num_subs > 0 else 90

        content.append(f'  child {{ node [concept] {{{branch_name}}} [clockwise from=60]')
        for sub in subs:
            safe_sub = escape_latex(str(sub))[:max_sub_len]
            content.append(f'    child [sibling angle={sub_angle}] {{ node [concept] {{{safe_sub}}} }}')
        content.append('  }')

    content.extend([';', '\\end{tikzpicture}'])
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
