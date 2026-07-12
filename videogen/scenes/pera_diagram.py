'''
Scene 35: PERA Diagram (Purdue Model)
Generates the standard Purdue Reference Model for ICS/SCADA security architecture.
'''
from typing import Dict, List, Any

def generate_pera_diagram(slide = None):
    '''Generate PERA Diagram scene.'''
    data = slide.get('content', { })
    levels = data.get('levels', [
        {'label': 'Level 5', 'description': {'type': 'full', 'text': 'Enterprise Network', 'style': 'it'}},
        {'label': 'Level 4', 'description': {'type': 'full', 'text': 'Business Planning', 'style': 'it'}},
        {'label': 'Level 3', 'description': {'type': 'full', 'text': 'Operations Mgmt', 'style': 'ics'}},
        {'label': 'Level 2', 'description': {'type': 'full', 'text': 'Supervisory Control', 'style': 'ics'}},
        {'label': 'Level 1', 'description': {'type': 'split', 'left': 'Safety Systems', 'right': 'Basic Control', 'style': 'ics'}},
        {'label': 'Level 0', 'description': {'type': 'full', 'text': 'Sensors/Actuators', 'style': 'ics'}}
    ])
    
    content = [
        '\\begin{center}',
        '\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}',
        '\\begin{tikzpicture}[',
        '    start chain=1 going below,',
        '    start chain=2 going right,',
        '    node distance=1.5mm,',
        '    desc/.style={',
        '        on chain=2, rectangle, rounded corners, draw=black, very thick,',
        '        text centered, text width=8cm, minimum height=10mm, fill=blue!20, font=\\sffamily',
        '    },',
        '    it/.style={fill=blue!5},',
        '    level_node/.style={',
        '        on chain=1, minimum height=10mm, text width=2.2cm, text centered, font=\\sffamily\\bfseries',
        '    }',
        ']'
    ]
    
    for i, level in enumerate(levels):
        label = level.get('label', '')
        desc = level.get('description', {})
        style = desc.get('style', '')
        
        # Level node on first chain
        content.append(f'    \\node [level_node] (L{i}) {{{label}}};')
        
        # Description node on second chain (starting at the level node)
        if desc.get('type') == 'split':
            content.append(f'    \\node [desc, {style}, text width=3.85cm, xshift=1mm] (D{i}L) at (L{i}.east) {{{desc.get("left", "")}}};')
            content.append(f'    \\node [desc, {style}, text width=3.85cm, xshift=1.5mm] (D{i}R) at (D{i}L.east) {{{desc.get("right", "")}}};')
        else:
            content.append(f'    \\node [desc, {style}, xshift=1mm] (D{i}) at (L{i}.east) {{{desc.get("text", "")}}};')

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    
    return content
