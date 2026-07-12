# Source Generated with Decompyle++
# File: data_flow.cpython-312.pyc (Python 3.12)

'''
Scene 13: Data Flow Diagram (DFD)
Template-based matrix layout for data flow diagrams.
'''
from typing import Dict, List, Any

import math

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = {'&': '\\&', '%': '\\%', '$': '\\$', '#': '\\#', '_': '\\_'}
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text

def generate_data_flow(slide = None):
    '''Generate Data Flow Diagram scene using a dynamic grid layout.'''
    data = slide.get('content', { })
    nodes_data = data.get('nodes', [])
    edges_data = data.get('edges', [])
    
    # Support old dict format if AI generated it
    if isinstance(nodes_data, dict):
        nodes_list = []
        for k, v in nodes_data.items():
            ntype = 'process'
            if 'source' in k: ntype = 'source'
            elif 'store' in k: ntype = 'datastore'
            elif 'sink' in k: ntype = 'sink'
            nodes_list.append({'id': k, 'label': v, 'type': ntype})
        nodes_data = nodes_list
        
    content = []
    content.append('\\begin{tikzpicture}[')
    content.append('  font=\\sffamily,')
    content.append('  source/.style={draw=white, line width=1.5pt, rounded corners, top color=yellow!10, bottom color=yellow!30, drop shadow, inner sep=6pt, text width=2.5cm, align=center, font=\\bfseries},')
    content.append('  process/.style={draw=white, line width=1.5pt, circle, top color=blue!10, bottom color=blue!30, drop shadow, minimum width=2.5cm, align=center, font=\\bfseries},')
    content.append('  sink/.style={source, top color=green!10, bottom color=green!30},')
    # Use standard rectangle for datastore if custom shape datastore isn't guaranteed
    content.append('  datastore/.style={draw=darkgray, line width=2pt, rounded corners, top color=gray!10, bottom color=gray!30, drop shadow, inner sep=6pt, text width=2.5cm, align=center, font=\\bfseries},')
    content.append('  to/.style={->, -{Stealth[length=3mm]}, thick, color=darkgray, shorten >=2pt, shorten <=2pt},')
    content.append(']')
    
    # Layout logic: Simple dynamic grid
    nodes_per_row = max(2, math.ceil(math.sqrt(len(nodes_data))))
    x_spacing = 5.0
    y_spacing = 3.5
    
    for i, node in enumerate(nodes_data):
        raw_id = str(node.get('id', f'n{i}'))
        safe_id = ''.join(c for c in raw_id if c.isalnum())
        node_type = node.get('type', 'process')
        if node_type not in ['source', 'process', 'sink', 'datastore']:
            node_type = 'process'
            
        label = escape_latex(node.get('label', node.get('text', 'Node')))
        
        row = i // nodes_per_row
        col = i % nodes_per_row
        
        x = col * x_spacing
        y = -row * y_spacing
        
        content.append(f'  \\node[{node_type}] ({safe_id}) at ({x}, {y}) {{{label}}};')

    for edge in edges_data:
        raw_from = str(edge.get('from', ''))
        raw_to = str(edge.get('to', ''))
        from_node = ''.join(c for c in raw_from if c.isalnum())
        to_node = ''.join(c for c in raw_to if c.isalnum())
        
        labels = edge.get('labels', [edge.get('label', '')])
        labels = [escape_latex(l) for l in labels if l]
        
        label_tex = ''
        if labels:
            label_tex = f' node[midway, above, fill=white, inner sep=2pt, rounded corners, font=\\scriptsize] {{{labels[0]}}}'
            if len(labels) > 1:
                label_tex += f' node[midway, below, fill=white, inner sep=2pt, rounded corners, font=\\scriptsize] {{{labels[1]}}}'
                
        content.append(f'  \\draw[to] ({from_node}) -- {label_tex} ({to_node});')
        
    content.append('\\end{tikzpicture}')
    return content

