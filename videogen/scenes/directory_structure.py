# Source Generated with Decompyle++
# File: directory_structure.cpython-312.pyc (Python 3.12)

"""
Scene 16: Directory Structure
Frantisek Burian style directory tree with 'growing' layout.
"""
from typing import Dict, List, Any

def count_visible_descendants(node = None):
    """
    Calculate the total vertical slots occupied by a node's children.
    Required for inserting 'missing' nodes to jump over subtrees.
    """
    children = node.get('children', [])
    if not children:
        return 0
    count = 0
    for child in children:
        count += 1
        count += count_visible_descendants(child)
    return count


def generate_child_nodes(node = None, indent = None):
    '''Recursive generation with spacer logic'''
    latex_parts = []
    children = node.get('children', [])
    for child in children:
        name = child.get('name', 'unnamed')
        style = child.get('style', '')
        node_opts = ''
        if style == 'selected':
            node_opts = 'selected'
        elif style == 'optional':
            node_opts = 'optional'
        opts_str = f''' [{node_opts}] ''' if node_opts else ''
        latex_parts.append(f'''{'  ' * indent}child {{ node{opts_str} {{{name}}}''')
        if 'children' in child and child['children']:
            latex_parts.append(generate_child_nodes(child, indent + 1))
        latex_parts.append(f'''{'  ' * indent}}}''')
        subtree_size = count_visible_descendants(child)
        if not subtree_size > 0:
            continue
        for _ in range(subtree_size):
            latex_parts.append(f'''{'  ' * indent}child [missing] {{}}''')
    return '\n'.join(latex_parts)


def generate_directory_structure(slide = None):
    '''Generate Directory Structure scene.'''
    data = slide.get('content', { })
    root = data.get('root', { })
    root_name = root.get('name', 'root')
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[')
    content.append('  font=\\sffamily,')
    content.append('  every node/.style={draw=black,thick,anchor=west},')
    content.append('  selected/.style={draw=red,fill=red!30},')
    content.append('  optional/.style={dashed,fill=gray!50},')
    content.append('  grow via three points={one child at (0.5,-0.7) and two children at (0.5,-0.7) and (0.5,-1.4)},')
    content.append('  edge from parent path={(\\tikzparentnode.south) |- (\\tikzchildnode.west)}]')
    content.append(f'''  \\node {{{root_name}}}''')
    children_latex = generate_child_nodes(root)
    content.append(children_latex)
    content.append('  ;')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

