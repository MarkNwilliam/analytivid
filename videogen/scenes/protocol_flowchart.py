# Source Generated with Decompyle++
# File: protocol_flowchart.cpython-312.pyc (Python 3.12)

'''
Scene 20: Protocol Flowchart
Advanced flowchart generator with support for path types (-|, |-) and responsive node styles.
Based on medical management protocol template.
'''
from typing import Dict, List, Any
import random

def latex_escape(text = None):
    '''Escape special LaTeX characters in text'''
    if not text:
        return ''
    if '$' in text:
        return text
    # Order matters: backslash must be first to avoid double-escaping
    replacements = [
        ('\\', '\\textbackslash{}'),
        ('&', '\\&'),
        ('%', '\\%'),
        ('#', '\\#'),
        ('_', '\\_'),
        ('{', '\\{'),
        ('}', '\\}'),
        ('~', '\\textasciitilde{}'),
        ('^', '\\textasciicircum{}')
    ]
    for char, replacement in replacements:
        text = text.replace(char, replacement)
    return text


def generate_protocol_flowchart(slide = None):
    '''Generate protocol flowchart scene.'''
    data = slide.get('content', { })
    nodes = data.get('nodes', [])
    edges = data.get('edges', [])
    max_depth = 0
    for node in nodes:
        position = node.get('position', '')
        depth = position.count('below of=') + position.count('below=')
        max_depth = max(max_depth, depth)
    if max_depth > 8:
        v_spacing = '1.2cm'
        h_spacing = '2.0cm'
        font_size = '\\footnotesize'
    elif max_depth > 5:
        v_spacing = '1.5cm'
        h_spacing = '2.5cm'
        font_size = '\\small'
    else:
        v_spacing = '2.0cm'
        h_spacing = '3.0cm'
        font_size = '\\normalsize'
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append(f'''\\begin{{tikzpicture}}[node distance={v_spacing} and {h_spacing}, align=center, >=stealth\',''')
    content.append('  every node/.style={on grid=false},')
    content.append('  thick, shorten >=2pt, shorten <=2pt]')
    content.append('  \\tikzset{')
    content.append(f'''    base/.style = {{rectangle, rounded corners=6pt, draw=black, minimum width=3.8cm, minimum height=1.3cm, text width=3.5cm, text centered, font=\\sffamily{font_size}, align=center, inner sep=3mm, fill=white}},''')
    content.append('    activityStarts/.style = {base},')
    content.append('    startstop/.style = {base},')
    content.append('    activityRuns/.style = {base},')
    content.append(f'''    process/.style = {{base, font=\\ttfamily{font_size}}},''')
    content.append('  }')
    colors = [
        'blue!20', 'red!20', 'green!20', 'orange!20', 'purple!20', 
        'yellow!20', 'cyan!20', 'magenta!20', 'lime!20', 'pink!20', 
        'teal!20', 'violet!20', 'brown!20', 'olive!20', 'gray!20'
    ]
    for i, node in enumerate(nodes):
        node_id = node.get('id', f'''node{i}''')
        node_type = node.get('type', 'process')
        node_text = latex_escape(node.get('text', ''))
        position = node.get('position', '')
        # Convert 'below of=' to 'below=of' for better positioning with the library
        position = position.replace('below of=', 'below=of ').replace('right of=', 'right=of ')
        position = position.replace('left of=', 'left=of ').replace('above of=', 'above=of ')
        
        style_map = {
            'startstop': 'startstop',
            'io': 'activityStarts',
            'process': 'process',
            'decision': 'activityRuns'
        }
        style = style_map.get(node_type, 'process')
        color = colors[i % len(colors)]
        node_opts = f'''{style}, fill={color}'''
        if position:
            node_opts += f''', {position}'''
        content.append(f'''  \\node ({node_id}) [{node_opts}] {{{node_text}}};''')
        
    for edge in edges:
        f_id = edge.get('from', '')
        t_id = edge.get('to', '')
        label = latex_escape(edge.get('label', ''))
        path_type = edge.get('path', 'direct')
        label_tex = f'''node[auto, font=\\small, pos=0.5] {{{label}}}''' if label else ''
        
        # Use rounded corners for all paths to avoid overlapping other nodes
        path_style = 'draw, ->, rounded corners=8pt'
        
        if path_type == '-|':
            content.append(f'''  \\path [{path_style}] ({f_id}) -| {label_tex} ({t_id});''')
            continue
        if path_type == '|-':
            content.append(f'''  \\path [{path_style}] ({f_id}) |- {label_tex} ({t_id});''')
            continue
        content.append(f'''  \\path [{path_style}] ({f_id}) -- {label_tex} ({t_id});''')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

