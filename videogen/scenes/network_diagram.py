'''
Scene: Network Diagram
- adjustbox overflow protection
- Adaptive radius and font sizing by node count
- Label truncation for long node names
- Predictive key support
'''
from typing import Dict, List, Any
import math

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_network_diagram(slide=None):
    data = slide.get('content', {})
    nodes = data.get('nodes', [])
    edges = data.get('edges') or data.get('connections', [])

    content = []
    content.append('\\definecolor{slate}{RGB}{44, 62, 80}')
    content.append('\\definecolor{emerald}{RGB}{39, 174, 96}')
    content.append('\\definecolor{coral}{RGB}{192, 57, 43}')
    content.append('\\definecolor{skyblue}{RGB}{52, 152, 219}')
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.append('\\begin{tikzpicture}[')
    content.append('  font=\\sffamily,')

    # ── Adaptive sizing ───────────────────────────────────────────
    num_nodes = len(nodes)
    if num_nodes > 10:
        node_font = '\\tiny\\bfseries'
        min_size = '1.5cm'
        label_len = 12
    elif num_nodes > 6:
        node_font = '\\scriptsize\\bfseries'
        min_size = '1.8cm'
        label_len = 15
    else:
        node_font = '\\small\\bfseries'
        min_size = '2.2cm'
        label_len = 18

    content.append(f'  base/.style={{circle, line width=1.2pt, minimum size={min_size}, align=center, inner sep=2pt, font=\\sffamily {node_font}, text=slate}},')
    content.append(f'  router/.style={{base, draw=slate!80, top color=white, bottom color=slate!10, drop shadow={{opacity=0.2}}}},')
    content.append(f'  switch/.style={{base, draw=slate!80, top color=white, bottom color=slate!10, rounded corners=2pt, rectangle, drop shadow={{opacity=0.2}}}},')
    content.append(f'  server/.style={{base, draw=emerald!80, top color=white, bottom color=emerald!5, drop shadow={{opacity=0.15}}}},')
    content.append(f'  client/.style={{base, draw=emerald!80, top color=white, bottom color=emerald!5, drop shadow={{opacity=0.15}}}},')
    content.append(f'  firewall/.style={{base, draw=coral!80, top color=white, bottom color=coral!5, diamond, aspect=1.2, drop shadow={{opacity=0.15}}}},')
    content.append(f'  net_cloud/.style={{draw=skyblue!80, top color=white, bottom color=skyblue!5, cloud, cloud puffs=11, cloud puff arc=120, minimum size={min_size}, align=center, font=\\sffamily {node_font}, text=slate}},')
    content.append('  netedge/.style={draw, -{Stealth[length=3mm]}, line width=1.1pt, color=slate!60}')
    content.append(']')

    if num_nodes == 0:
        content.append('\\node[font=\\sffamily\\small, text=gray] at (0,0) {No nodes provided};')
        content.append('\\end{tikzpicture}')
        content.append('\\end{adjustbox}')
        content.append('\\end{center}')
        return content

    radius = max(3.0, min(num_nodes * 0.8, 5.5))
    id_map = {}

    for i, node in enumerate(nodes):
        raw_id = str(node.get('id', i))
        safe_id = 'n_' + ''.join(c for c in raw_id if c.isalnum())
        id_map[raw_id] = safe_id

        label = escape_latex(str(node.get('label') or node.get('text') or node.get('name', 'Node')))[:label_len]
        ntype = str(node.get('type', 'router')).lower()

        style_map = {
            'router': 'router', 'switch': 'switch', 'server': 'server',
            'client': 'client', 'firewall': 'firewall', 'cloud': 'net_cloud'
        }
        style = style_map.get(ntype, 'router')

        angle = 90 - (360 * i / num_nodes)
        x = radius * math.cos(math.radians(angle))
        y = radius * math.sin(math.radians(angle))

        content.append(f'  \\node[{style}] ({safe_id}) at ({x:.2f}, {y:.2f}) {{{label}}};')

    for edge in edges:
        raw_from = str(edge.get('from', ''))
        raw_to = str(edge.get('to', ''))
        from_node = id_map.get(raw_from, 'n_' + ''.join(c for c in raw_from if c.isalnum()))
        to_node = id_map.get(raw_to, 'n_' + ''.join(c for c in raw_to if c.isalnum()))
        label = escape_latex(str(edge.get('label') or edge.get('text', '')))[:15]

        path_cmd = f'  \\draw[netedge] ({from_node}) to [bend left=10] '
        if label:
            path_cmd += f'node [midway, fill=white, fill opacity=0.8, text opacity=1, inner sep=1.5pt, rounded corners=2pt, font=\\tiny\\bfseries, text=slate] {{{label}}} '
        path_cmd += f'({to_node});'
        content.append(path_cmd)

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
