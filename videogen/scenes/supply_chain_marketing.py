# Source Generated with Decompyle++
# File: supply_chain_marketing.cpython-312.pyc (Python 3.12)

'''
Scene 36: Supply Chain Marketing Diagram
Generates an Ashutosh Prasad style marketing channel diagram with 1 manufacturer and 2 retailers.
Features forked arrows and lateral competition arcs.
'''
from typing import Dict, List, Any

def generate_supply_chain_marketing(slide = None):
    '''Generate Supply Chain Marketing Diagram scene.'''
    data = slide.get('content', { })
    root = data.get('root', { })
    root_text = root.get('text', 'MANUFACTURER')
    children = root.get('children', [])
    c1 = children[0] if len(children) > 0 else {
        'text': 'RETAILER 1',
        'label': 'Rate 1',
        'id': 'r1' }
    c2 = children[1] if len(children) > 1 else {
        'text': 'RETAILER 2',
        'label': 'Rate 2',
        'id': 'r2' }
    c1_text = c1.get('text', '')
    c2_text = c2.get('text', '')
    c1_label = c1.get('label', '')
    c2_label = c2.get('label', '')
    r1_id = 'retailer1'
    r2_id = 'retailer2'
    rels_latex = []
    relationships = root.get('relationships', [])
    for rel in relationships:
        src = r1_id if rel.get('source') == c1.get('id') else r2_id
        tgt = r2_id if rel.get('target') == c2.get('id') else r1_id
        lbl = rel.get('label', '')
        if not rel.get('style') == 'dashed_arc':
            continue
        rels_latex.append(f'''\\draw[<->, >=latex\', shorten >=2pt, shorten <=2pt, bend right=45, thick, dashed] ({src}.south) to node[auto, swap] {{{lbl}}}({tgt}.south);''')
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[node distance=1.5cm, auto, font=\\sffamily\\bfseries]')
    content.append('  \\tikzset{')
    content.append('    mynode/.style={rectangle, rounded corners, draw=black, top color=white, bottom color=yellow!50, very thick, inner sep=1.2em, minimum size=3.5em, text centered},')
    content.append("    myarrow/.style={->, >=latex', shorten >=1pt, thick, line width=1.5pt},")
    content.append('    mylabel/.style={text width=8em, text centered, font=\\sffamily\\small}')
    content.append('  }')
    content.append(f'''\\node[mynode] (manufacturer) {{{root_text}}};''')
    content.append('\\node[below=3.5cm of manufacturer] (dummy) {};')
    content.append(f'''\\node[mynode, left=of dummy] ({r1_id}) {{{c1_text}}};''')
    content.append(f'''\\node[mynode, right=of dummy] ({r2_id}) {{{c2_text}}};''')
    content.append(f'''\\node[mylabel, below left=of manufacturer, xshift=1.5cm] (label1) {{{c1_label}}};''')
    content.append(f'''\\node[mylabel, below right=of manufacturer, xshift=-1.5cm] (label2) {{{c2_label}}};''')
    content.append(f'''\\draw[myarrow] (manufacturer.south) -- ++(-.5,0) -- ++(0,-1.5) -| ({r1_id}.north);''')
    content.append(f'''\\draw[myarrow] (manufacturer.south) -- ++(.5,0) -- ++(0,-1.5) -| ({r2_id}.north);''')
    content.extend(rels_latex)
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

