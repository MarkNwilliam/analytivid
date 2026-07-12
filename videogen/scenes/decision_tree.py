# Source Generated with Decompyle++
# File: decision_tree.cpython-312.pyc (Python 3.12)

'''
Scene 12: Decision Tree
Flowchart generator supporting blocks, diamonds, clouds, and complex positioning
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = {'&': '\\&', '%': '\\%', '$': '\\$', '#': '\\#', '_': '\\_'}
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text


def generate_style_definitions(styles=None):
    '''Generate TikZ style definitions using advanced color theory'''
    # Palette definition
    # Primary (Question): Slate Navy
    # Success (Yes): Emerald
    # Warning (No): Terracotta
    # Info: Sky Blue
    
    style_code = [
        '\\definecolor{slate}{RGB}{44, 62, 80}',
        '\\definecolor{emerald}{RGB}{39, 174, 96}',
        '\\definecolor{terracotta}{RGB}{192, 57, 43}',
        '\\definecolor{skyblue}{RGB}{52, 152, 219}'
    ]
    
    # Default premium styles
    defaults = {
        'block': 'rectangle, draw=slate!80, line width=0.8pt, rounded corners=8pt, drop shadow={opacity=0.2, shadow xshift=2pt, shadow yshift=-2pt}, top color=white, bottom color=slate!5, text width=3.5cm, text centered, minimum height=1.3cm, font=\\sffamily\\small\\bfseries, on grid',
        'diamond': 'diamond, draw=slate!80, line width=0.8pt, drop shadow={opacity=0.2}, top color=white, bottom color=slate!10, text width=2.8cm, text centered, inner sep=0pt, font=\\sffamily\\small\\bfseries, aspect=1.4, on grid',
        'yes': 'rectangle, draw=emerald!80, line width=0.8pt, rounded corners=8pt, drop shadow={opacity=0.1}, top color=white, bottom color=emerald!5, text width=3.2cm, text centered, minimum height=1.2cm, font=\\sffamily\\small\\bfseries, on grid',
        'no': 'rectangle, draw=terracotta!80, line width=0.8pt, rounded corners=8pt, drop shadow={opacity=0.1}, top color=white, bottom color=terracotta!5, text width=3.2cm, text centered, minimum height=1.2cm, font=\\sffamily\\small\\bfseries, on grid',
        'info': 'rectangle, draw=skyblue!80, line width=0.8pt, rounded corners=8pt, drop shadow={opacity=0.1}, top color=white, bottom color=skyblue!5, text width=3.2cm, text centered, minimum height=1.2cm, font=\\sffamily\\small\\bfseries, on grid'
    }
    
    all_styles = defaults.copy()
    if styles:
        for name, d in styles.items():
            if isinstance(d, str):
                all_styles[name] = d
            else:
                parts = []
                shape = d.get('shape', 'rectangle')
                color = d.get('color', 'slate')
                parts.append(shape)
                parts.append(f"draw={color}!80, line width=0.8pt")
                parts.append(f"top color=white, bottom color={color}!8")
                parts.append("rounded corners=8pt, drop shadow={opacity=0.15}, on grid")
                parts.append(f"text width={d.get('text_width', '3.2cm')}")
                parts.append("text centered, font=\\sffamily\\small\\bfseries")
                all_styles[name] = ', '.join(parts)

    style_code.append('\\tikzset{')
    for name, definition in all_styles.items():
        style_code.append(f'  custom_{name}/.style={{{definition}}},')
    style_code.append('}')
    return '\n'.join(style_code)


def generate_node_position(node=None):
    '''Generate positioning string with optimal white-space and scalability'''
    position = node.get('position', {})
    if not position or position.get('type') == 'absolute':
        return ''
    
    if position.get('type') == 'relative':
        anchor = position.get('anchor', '')
        direction = position.get('direction', 'below').strip()
        
        # Color theory - map keywords to semantic styles if not explicitly set
        node_id = str(node.get('id', '')).lower()
        node_text = str(node.get('text', '')).lower()
        
        node_distance = position.get('node_distance')
        if not node_distance:
            # Trees need wider horizontal spread than vertical
            if 'left' in direction or 'right' in direction:
                node_distance = '4.5cm'
            else:
                node_distance = '2.8cm'
                
        return f'{direction}=of {anchor}, node distance={node_distance}'
    return ''


def generate_edge_path(edge = None):
    '''Generate premium fluid edge paths'''
    from_node = edge.get('from', '')
    to_node = edge.get('to', '')
    style = edge.get('style', '-{Stealth[length=3.5mm]}, line width=1.1pt, draw=slate!60')
    path_type = edge.get('path_type', '..') # Default to curved
    dashed = edge.get('dashed', False)
    label = edge.get('label', None)
    if isinstance(label, str):
        label = {'text': label}
    
    # Advanced: Use curved paths for a more organic tree feel
    # This requires 'in' and 'out' angles or just 'bend left/right'
    path_cmd = f'''    \\draw [{style}'''
    if dashed:
        path_cmd += ', dashed'
    
    if path_type == '..':
        # Auto-calculate curves based on relative position if possible
        # Defaulting to a clean vertical-to-center curve flow
        path_cmd += f'''] ({from_node}) to [out=-90, in=90] '''
    else:
        path_cmd += f'''] ({from_node}) {path_type} '''
        
    if label:
        label_text = label if isinstance(label, str) else label.get('text', '')
        # Use a pill-style label background for readability
        l_style = 'midway, fill=white, fill opacity=0.9, text opacity=1, inner sep=2pt, rounded corners=2pt, font=\\scriptsize\\sffamily\\bfseries, text=slate'
        path_cmd += f'''node [{l_style}] {{{label_text}}} '''
        
    path_cmd += f'''({to_node});'''
    return path_cmd


def generate_decision_tree(slide = None):
    '''Generate decision tree / advanced flowchart scene.'''
    data = slide.get('content', { })
    config = data.get('config', { })
    styles = data.get('styles', { })
    nodes = data.get('nodes', [])
    edges = data.get('edges', [])
    # Also support 'tree' format (convert to nodes/edges)
    tree = data.get('tree', {})
    if not nodes and tree:
        nodes = [{'id': 'root', 'text': tree.get('name', tree.get('label', 'Root'))}]
        def flatten_tree(node, parent_id=None):
            results = []
            for child in node.get('children', []):
                cid = child.get('id', child.get('name', 'n' + str(id(child))))
                ctext = child.get('name', child.get('label', 'Node'))
                results.append({'id': cid, 'text': ctext})
                if parent_id:
                    edges.append({'from': parent_id, 'to': cid, 'label': child.get('edge_label', '')})
                results.extend(flatten_tree(child, cid))
            return results
        nodes.extend(flatten_tree(tree, 'root'))
    content = []
    content.append('% Define block styles')
    content.append(generate_style_definitions(styles))
    node_distance = config.get('node_distance', '3cm')
    content.append(f'''\\begin{{tikzpicture}}[node distance = {node_distance}, >=Stealth, font=\\sffamily]''')
    content.append('    % Place nodes')
    for i, node in enumerate(nodes):
        node_id = node.get('id', f'''node{i}''')
        node_type = node.get('type', 'block')
        
        # Auto-semantic styling
        node_text_raw = str(node.get('text', '')).lower()
        if 'yes' in node_text_raw or 'success' in node_text_raw or 'emerald' in node_type:
            node_type = 'yes'
        elif 'no' in node_text_raw or 'fail' in node_text_raw or 'terracotta' in node_type:
            node_type = 'no'
            
        node_style = 'custom_' + node_type
        node_text = escape_latex(node.get('text', node.get('label', '')))
        position_str = generate_node_position(node)
        
        if position_str:
            content.append(f'''    \\node [{node_style}, {position_str}] ({node_id}) {{{node_text}}};''')
        else:
            content.append(f'''    \\node [{node_style}] ({node_id}) {{{node_text}}};''')
    content.append('    % Draw edges')
    for edge in edges:
        content.append(generate_edge_path(edge))
    content.append('\\end{tikzpicture}')
    return content

