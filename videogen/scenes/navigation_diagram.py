# Source Generated with Decompyle++
# File: navigation_diagram.cpython-312.pyc (Python 3.12)

'''
Scene 25: Navigation Diagram
IMU/INS Block diagram with central navigation equations, 
sensor inputs, and estimated state outputs.
Supports background boxes for functional grouping.
'''
from typing import Dict, List, Any

def generate_navigation_diagram(slide = None):
    '''Generate navigation diagram scene.'''
    data = slide.get('content', { })
    central = data.get('central_block', {
        'text': 'Navigation equations',
        'width': '6em',
        'height': '12em',
        'color': 'red!20' })
    inputs = data.get('input_blocks', [])
    outputs = data.get('output_arrows', [])
    bg_boxes = data.get('background_boxes', [])
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[')
    content.append('    sensor/.style={draw, fill=blue!20, text width=6em, text centered, minimum height=2.5em, rounded corners},')
    content.append('    ann/.style={above, text width=5em, font=\\footnotesize, align=center},')
    content.append(f'''    naveqs/.style={{sensor, text width={central.get('width', '6em')}, fill={central.get('color', 'red!20')}, minimum height={central.get('height', '10em')}}}''')
    content.append(']')
    content.append('    \\def\\blockdist{2.5}')
    content.append('    \\def\\edgedist{2.8}')
    content.append(f'''    \\node (naveq) [naveqs] {{{central.get('text', 'Navigation equations')}}};''')
    input_ids = []
    for i, inp in enumerate(inputs):
        text = inp.get('text', f'''Input {i}''')
        node_id = text.replace('-', '').replace(' ', '').lower() + str(i)
        pos = inp.get('position', str(180 - i * 40))
        content.append(f'''    \\path (naveq.{pos})+(-\\blockdist,0) node ({node_id}) [sensor] {{{text}}};\n''')
        input_ids.append(node_id)
    for i, inp in enumerate(inputs):
        node_id = input_ids[i]
        label = inp.get('label', '')
        content.append(f'''    \\path [draw, ->, thick] ({node_id}) -- node [above, font=\\small] {{{label}}} (naveq.west |- {node_id}) ;''')
    for i, out in enumerate(outputs):
        text = out.get('text', '')
        label = out.get('label', '')
        pos = out.get('position', str(40 - i * 20))
        content.append(f'''    \\draw [->, thick] (naveq.{pos}) -- node [ann] {{{text}}} + (\\edgedist,0) node[right] {{{label}}};''')
    if bg_boxes:
        content.append('    \\begin{pgfonlayer}{background}')
        if len(bg_boxes) >= 1 and input_ids:
            first = input_ids[0]
            last = input_ids[-1]
            label = bg_boxes[0].get('label', 'IMU')
            color = bg_boxes[0].get('color', 'blue!10')
            content.append(f'''    \\node[fill={color}, rounded corners, draw=black!50, dashed, fit=({' '.join(input_ids)})] (box0) {{}};''')
            content.append(f'''    \\node[below=0.1cm of box0, font=\\bfseries\\sffamily] {{{label}}};''')
        if len(bg_boxes) >= 2:
            label = bg_boxes[1].get('label', 'INS')
            color = bg_boxes[1].get('color', 'yellow!20')
            nodes_to_fit = [
                'naveq']
            if input_ids:
                nodes_to_fit.append('box0')
            content.append(f'''    \\node[fill={color}, rounded corners, draw=black!50, dashed, fit=({' '.join(nodes_to_fit)}), xshift=-0.2cm, inner sep=15pt] (box1) {{}};''')
            content.append(f'''    \\node[anchor=north west, font=\\bfseries\\sffamily] at (box1.north west) {{{label}}};''')
        content.append('    \\end{pgfonlayer}')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

