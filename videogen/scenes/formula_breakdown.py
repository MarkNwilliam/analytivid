'''
Scene: Formula Breakdown
Displays a central formula at the top and a detailed grid of variable explanations below.
Optimized for clarity and premium aesthetics.
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    if text.startswith('\\') and len(text) > 1:
        return text # Assume it's a LaTeX command like \hbar
    # Order matters: backslash must be first
    replacements = [
        ('\\', '\\textbackslash{}'),
        ('&', '\\&'),
        ('%', '\\%'),
        ('$', '\\$'),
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

def generate_formula_breakdown(slide=None):
    '''Generate a premium formula breakdown scene.'''
    data = slide.get('content', {})
    # Support both 'equation' (legacy) and 'formula' (new AI)
    equation = data.get('equation') or data.get('formula') or ''
    # Support both 'variables' (legacy) and 'parts' (new AI)
    variables = data.get('variables') or data.get('parts') or []
    title = slide.get('title', 'Formula Breakdown')
    
    content = []
    
    # Define colors
    content.extend([
        '\\definecolor{math_blue}{RGB}{30, 144, 255}',
        '\\definecolor{math_bg}{RGB}{245, 248, 255}',
        '\\definecolor{slate}{RGB}{44, 62, 80}'
    ])
    
    # 1. Main Equation Box
    content.append('\\begin{tcolorbox}[colback=math_bg, colframe=math_blue, arc=10pt, boxrule=2pt, width=0.8\\textwidth, center title, title=\\textbf{\\sffamily Main Formula}]')
    content.append(f'    \\[ \\Large {equation} \\]')
    content.append('  \\end{tcolorbox}')
    
    content.append('\\vspace{0.4cm}')
    
    # 2. Variable Grid
    if variables:
        # We'll use a TikZ matrix or multi-column layout for the grid
        content.append('\\begin{tikzpicture}[')
        content.append('    varbox/.style={rectangle, draw=slate!30, fill=white, rounded corners=6pt, inner sep=10pt, text width=4.5cm, minimum height=1.8cm, drop shadow={opacity=0.1}, font=\\sffamily},')
        content.append('    symbol/.style={circle, fill=math_blue!10, text=math_blue, font=\\large\\bfseries, minimum size=0.8cm, inner sep=0pt}')
        content.append('  ]')
        
        num_vars = len(variables)
        cols = 3 if num_vars > 4 else 2
        
        for i, var in enumerate(variables):
            row = i // cols
            col = i % cols
            
            x = col * 5.2
            y = -row * 2.2
            
            # Map symbol/name/description from various possible keys
            sym = escape_latex(var.get('symbol') or var.get('label', '?'))
            name = escape_latex(var.get('name') or var.get('label', 'Variable'))
            desc = escape_latex(var.get('description') or var.get('explanation', ''))
            
            # Node content
            node_id = f'v{i}'
            node_text = f'\\textbf{{{name}}}\\\\ \\scriptsize {desc}'
            
            content.append(f'    \\node[varbox] ({node_id}) at ({x}, {y}) {{{node_text}}};')
            # Add the symbol as a badge
            content.append(f'    \\node[symbol] at ({node_id}.north west) {{\\({sym}\\)}};')
            
        content.append('\\end{tikzpicture}')
        
    return content
