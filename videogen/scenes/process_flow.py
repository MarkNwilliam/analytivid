'''
Scene 28: Process Flow
A linear chain of process steps using TikZ chains library.
'''
from typing import Dict, List, Any

def calculate_font_size(length = None):
    '''Calculate appropriate font size based on text length for Beamer.'''
    if length > 20:
        return '\\tiny'
    if length > 15:
        return '\\scriptsize'
    if length > 10:
        return '\\footnotesize'
    return '\\small'

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = {'&': '\\&', '%': '\\%', '$': '\\$', '#': '\\#', '_': '\\_'}
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text

def truncate_text(text = '', max_length = 25):
    '''Truncate text if too long.'''
    text = escape_latex(text)
    if len(text) > max_length:
        return text[:max_length - 3] + '..'
    return text

def generate_process_flow(slide=None):
    '''Generate highly scalable Process Flow with snake-wrapping and premium visuals'''
    data = slide.get('content', {})
    nodes = data.get('nodes', ['Step 1', 'Step 2', 'Step 3', 'Step 4', 'Step 5'])
    labels = data.get('labels', [])
    config = data.get('config', {})
    
    from .design_system import wrap_text_label
    
    # Design Tokens
    content = [
        '\\definecolor{slate}{RGB}{44, 62, 80}',
        '\\definecolor{emerald}{RGB}{39, 174, 96}',
        '\\begin{tikzpicture}[',
        '    node distance = 3.5cm and 4.2cm,', # Vertical and Horizontal spacing
        '    stepnode/.style={rectangle, draw=slate!80, line width=0.8pt, rounded corners=8pt, drop shadow={opacity=0.2}, top color=white, bottom color=slate!5, text width=3.2cm, text centered, minimum height=1.3cm, font=\\sffamily\\small\\bfseries},',
        '    flowedge/.style={->, >={Stealth[length=3.5mm]}, thick, draw=slate!60, line width=1.2pt}',
        ']'
    ]
    
    nodes_per_row = config.get('nodes_per_row', 4)
    
    for i, node_text in enumerate(nodes):
        row = i // nodes_per_row
        col = i % nodes_per_row
        
        # Determine direction based on row (Snake pattern)
        if row % 2 == 1:
            col = (nodes_per_row - 1) - col
            
        # Wrap node text at word boundaries
        safe_text = escape_latex(node_text)
        if len(safe_text) > 25:
            label_lines = wrap_text_label(safe_text, max_line_len=25)
            safe_text = ' '.join(label_lines)[:25]
        
        # Position logic — use coordinate-based grid (snake pattern)
        x = col * 4.5
        y = -row * 2.5
        
        # Semantic coloring - emerald for the last step
        style = "stepnode"
        if i == len(nodes) - 1:
            style = "stepnode, draw=emerald!80, bottom color=emerald!5"
            
        content.append(f'  \\node[{style}] (n{i}) at ({x:.1f}, {y:.1f}) {{{safe_text}}};')
        
    # Draw connections
    for i in range(len(nodes) - 1):
        label_text = labels[i] if i < len(labels) else ""
        label_cmd = ""
        if label_text:
            safe_label = escape_latex(label_text)
            if len(safe_label) > 18:
                label_lines = wrap_text_label(safe_label, max_line_len=18)
                safe_label = ' '.join(label_lines)[:18]
            label_cmd = f'node [midway, fill=white, fill opacity=0.8, text opacity=1, inner sep=1pt, font=\\scriptsize\\bfseries] {{{safe_label}}}'
            
        content.append(f'  \\draw[flowedge] (n{i}) -- {label_cmd} (n{i+1});')
            
    content.append('\\end{tikzpicture}')
    return content
