'''
Scene: Hierarchy Tree — v2 Hardened
- Dynamic sibling distance based on tree width
- Up to 5 depth levels with distinct styling
- Color palette cycles at deep levels
- Edge style control (curved, straight, angled)
- Node descriptions (subtitle line)
- Icon/badge support per node
- Predictive "OR" logic for AI-generated keys
'''
import math
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                    ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                    ('}','\\}'),('~','\\textasciitilde{}')]
    for char, rep in replacements:
        text = text.replace(char, rep)
    return text

from .design_system import get_color_at

def _get_depth_style(depth):
    color = get_color_at(depth)
    font = '\\normalsize' if depth == 0 else ('\\small' if depth < 3 else '\\footnotesize')
    return f'{color}!20', f'{color}!60', font

def _count_leaves(node):
    # Predictive: Support 'children', 'sub_items', 'items', 'nodes'
    children = node.get('children') or node.get('sub_items') or node.get('items') or node.get('nodes') or []
    if not children:
        return 1
    return sum(_count_leaves(c) for c in children)

def _tree_depth(node):
    # Predictive: Support 'children', 'sub_items', 'items', 'nodes'
    children = node.get('children') or node.get('sub_items') or node.get('items') or node.get('nodes') or []
    if not children:
        return 0
    return 1 + max(_tree_depth(c) for c in children)

def _render_node(node, depth=0):
    # Predictive: Support 'name', 'title', 'label'
    name     = escape_latex(node.get('name') or node.get('title') or node.get('label', 'Node'))
    # Predictive: Support 'desc', 'description', 'explanation', 'subtitle'
    subtitle = escape_latex(node.get('desc') or node.get('description') or node.get('explanation') or node.get('subtitle', ''))
    
    # Predictive: Support 'children', 'sub_items', 'items', 'nodes'
    children = node.get('children') or node.get('sub_items') or node.get('items') or node.get('nodes') or []

    fill_c, draw_c, font_cmd = _get_depth_style(depth)

    # Build node label — optionally with subtitle
    if subtitle:
        inner = f'\\textbf{{{name}}}\\\\ {{\\tiny {subtitle}}}'
    else:
        inner = f'\\textbf{{{name}}}'

    node_str = f'node[my_node, fill={fill_c}, draw={draw_c}, font={font_cmd}\\sffamily] {{{inner}}}'

    if children:
        parts = [_render_node(c, depth + 1) for c in children]
        child_block = '\n'.join(f'    child {{ {p} }}' for p in parts)
        node_str += '\n' + child_block

    return node_str

def generate_hierarchy_tree(slide=None):
    '''Generate a premium hierarchy tree diagram scene.'''
    data = slide.get('content', {})
    
    # Flexibility: Support 'tree' key OR direct data in content
    root = data.get('tree')
    if not root and ('name' in data or 'title' in data or 'label' in data):
        root = data
    
    edge_style = data.get('edge_style', 'angled')  # "angled", "curved", "straight"

    if not root:
        return ['\\begin{center}\\textit{No tree data.}\\end{center}']

    # ── Compute dynamic sibling distances ─────────────────────────
    max_leaves = _count_leaves(root)
    depth = _tree_depth(root)

    # Sibling distance scales with total leaf count
    sib1 = max(3.0, min(8.0, max_leaves * 1.2))
    sib2 = max(2.0, sib1 * 0.55)
    sib3 = max(1.5, sib2 * 0.55)
    sib4 = max(1.2, sib3 * 0.55)

    # Level distance compresses with depth
    lvl_dist = max(1.5, 2.5 - depth * 0.15)

    # Edge style
    edge_map = {
        'angled':   '',              # default TikZ (angled edges)
        'curved':   'edge from parent/.style={draw, bend right=10}',
        'straight': 'edge from parent/.style={draw}',
    }
    edge_opt = edge_map.get(edge_style, '')

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[>=stealth, thick,')
    content.append(f'    level 1/.style={{sibling distance={sib1:.1f}cm, level distance={lvl_dist:.1f}cm}},')
    content.append(f'    level 2/.style={{sibling distance={sib2:.1f}cm, level distance={lvl_dist:.1f}cm}},')
    content.append(f'    level 3/.style={{sibling distance={sib3:.1f}cm, level distance={lvl_dist:.1f}cm}},')
    content.append(f'    level 4/.style={{sibling distance={sib4:.1f}cm, level distance={lvl_dist:.1f}cm}},')
    content.append('    my_node/.style={rectangle, rounded corners=8pt, draw, text width=2.5cm,')
    content.append('        minimum height=0.75cm, align=center, inner sep=4pt},')
    if edge_opt:
        content.append(f'    {edge_opt}')
    content.append('  ]')

    tree_code = _render_node(root, 0)
    content.append(f'  \\{tree_code};')

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
