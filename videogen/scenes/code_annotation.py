'''
Scene 11: Code Annotator
Row-Based Layout Engine for code with side-by-side explanations
'''
from typing import Dict, List

def latex_escape(text = None):
    '''Simple escape for LaTeX special characters'''
    if text is None: return ""
    replacements = {
        '&': '\\&',
        '%': '\\%',
        '$': '\\$',
        '#': '\\#',
        '_': '\\_',
        '{': '\\{',
        '}': '\\}',
        '~': '\\textasciitilde{}',
        '^': '\\textasciicircum{}' 
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text

def generate_code_annotation(slide = None):
    '''Generate code annotation scene.'''
    data = slide.get('content', { })
    rows = data.get('rows', [])
    config = data.get('config', { })
    code_width = config.get('code_width', '7cm')
    explain_x = config.get('explain_x', '8cm')
    
    content = [
        '\\begin{center}',
        '\\begin{tikzpicture}[',
        '    node distance=0.6cm,',
        '    code_node/.style={',
        '        anchor=north west, ',
        '        font=\\ttfamily\\small, ',
        f'        text width={code_width}, ',
        '        align=left,',
        '        inner ysep=4pt',
        '    },',
        '    explain_node/.style={',
        '        anchor=north west, ',
        '        font=\\sffamily\\bfseries\\tiny, ',
        '        text width=4cm, ',
        '        align=left, ',
        '        fill=green!10, ',
        '        rounded corners=2pt,',
        '        inner sep=4pt,',
        '        blur shadow={shadow blur steps=5}',
        '    },',
        '    arrow_style/.style={',
        '        ->, >=stealth, thick, color=black!60, dashed, shorten >= -1mm',
        '    }',
        ']'
    ]
    
    prev_node = None
    for i, row in enumerate(rows):
        code_txt = latex_escape(row.get('code', ''))
        # Replace leading spaces with hspace for indentation
        leading_spaces = len(code_txt) - len(code_txt.lstrip())
        if leading_spaces > 0:
            code_txt = f"\\hspace{{{0.3 * leading_spaces}cm}}" + code_txt.lstrip()
            
        explain_txt = latex_escape(row.get('explain', ''))
        row_id = f'row{i}'
        
        # Place code node
        if i == 0:
            content.append(f'  \\node[code_node] ({row_id}_code) {{{code_txt}}};')
        else:
            content.append(f'  \\node[code_node, below=of {prev_node}_code] ({row_id}_code) {{{code_txt}}};')
            
        # Place explanation if exists
        if explain_txt:
            content.append(f'  \\node[explain_node] ({row_id}_exp) at ({explain_x}, 0|-{row_id}_code.north) {{{explain_txt}}};')
            content.append(f'  \\draw[arrow_style] ({row_id}_exp.west) -- ({row_id}_code.east);')
            
        prev_node = row_id
        
    content.append('\\end{tikzpicture}')
    content.append('\\end{center}')
    
    return content
