# Source Generated with Decompyle++
# File: tikz_flowchart.cpython-312.pyc (Python 3.12)

'''
Scene 19: TikZ Flowchart (EPC Style)
Advanced flowchart generator with support for:
- Complex node content (tabular, itemized lists)
- Flexible positioning (absolute, relative, grid)
- Advanced edge routing (bend, loops, labels)
'''
from typing import Dict, List, Any

def escape_latex(text = None):
    '''Escape special LaTeX characters'''
    if not isinstance(text, str): return str(text)
    if '$' in text:
        return text
    replacements = {
        '&': '\\&',
        '%': '\\%',
        '_': '\\_',
        '#': '\\#',
        '{': '\\{',
        '}': '\\}' }
    for char, escaped in replacements.items():
        text = text.replace(char, escaped)
    return text


def generate_node_content(content = None):
    '''Generate complex node content (tables, itemized lists, etc.)'''
    content_type = content.get('type', 'simple')
    if content_type == 'simple':
        return escape_latex(content.get('text', ''))
    if None == 'tabular':
        sections = content.get('sections', [])
        tabular_content = '\\begin{tabular}{l}\n'
        for i, section in enumerate(sections):
            title = section.get('title', '')
            if title:
                tabular_content += f'''  \\textbf{{{title}}}\\\\\\n'''
            prefix = section.get('prefix', '')
            if prefix:
                tabular_content += f'''  {prefix} '''
            items = section.get('items', [])
            if items:
                parbox_width = section.get('parbox_width', '4cm')
                tabular_content += f'''  \\parbox{{{parbox_width}}}{{\\begin{{itemize}}\n'''
                for item in items:
                    tabular_content += f'''   \\item {item}\n'''
                tabular_content += '  \\end{itemize}\n  }'
            text = section.get('text', '')
            if text:
                parbox_width = section.get('parbox_width', '4cm')
                tabular_content += f'''  \\parbox{{{parbox_width}}}{{{text}}}'''
            if i < len(sections) - 1:
                tabular_content += '\\\\[1em]\n'
                continue
            tabular_content += '\n'
        tabular_content += ' \\end{tabular}'
        return tabular_content
    if None == 'table':
        rows = content.get('rows', [])
        fmt = content.get('format', 'l|l')
        table_content = f'''\\begin{{tabular}}{{{fmt}}}\n'''
        for row in rows:
            table_content += ' & '.join(row) + ' \\\\\n'
        table_content += '\\end{tabular}'
        return table_content


def generate_node_position(node = None):
    '''Generate TikZ positioning code'''
    position = node.get('position', {
        'type': 'absolute' })
    pos_type = position.get('type', 'absolute')
    if pos_type == 'relative':
        anchor = position.get('anchor', '')
        direction = position.get('direction', 'right of')
        distance = position.get('distance', '')
        yshift = position.get('yshift', '')
        xshift = position.get('xshift', '')
        if ' of' in direction:
            direction = direction.replace(' of', '')
            pos_str = f'''{direction}=of {anchor}'''
        else:
            pos_str = f'''{direction}={anchor}'''
        if distance:
            pos_str += f''', node distance={distance}'''
        if yshift:
            pos_str += f''', yshift={yshift}'''
        if xshift:
            pos_str += f''', xshift={xshift}'''
        return pos_str
    if None == 'grid':
        row = position.get('row', 0)
        col = position.get('col', 0)
        return f'''at ({col * 3}, {-row * 3})'''


def generate_style_definition(style_def = None):
    '''Generate TikZ style string'''
    style_parts = []
    if style_def.get('shape'):
        style_parts.append(style_def['shape'])
    if style_def.get('rounded_corners'):
        style_parts.append('rounded corners')
    if style_def.get('draw'):
        style_parts.append(f'''draw={style_def['draw']}''')
    if style_def.get('fill'):
        style_parts.append(f'''fill={style_def['fill']}''')
    if style_def.get('minimum_height'):
        style_parts.append(f'''minimum height={style_def['minimum_height']}''')
    if style_def.get('minimum_width'):
        style_parts.append(f'''minimum width={style_def['minimum_width']}''')
    if style_def.get('inner_sep'):
        style_parts.append(f'''inner sep={style_def['inner_sep']}''')
    if style_def.get('text_centered'):
        style_parts.append('text centered')
    return ', '.join(style_parts)


def generate_tikz_flowchart(slide = None):
    '''Generate generic TikZ flowchart scene.'''
    data = slide.get('content', { })
    styles = data.get('styles', { })
    nodes = data.get('nodes', [])
    edges = data.get('edges', [])
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append("\\begin{tikzpicture}[>=stealth', node distance=2.5cm and 3.5cm, thick, shorten >=2pt, shorten <=2pt]")
    for style_name, style_def in styles.items():
        style_str = generate_style_definition(style_def)
        content.append(f'''  \\tikzset{{ {style_name}/.style={{ {style_str} }} }}''')
    for i, node in enumerate(nodes):
        node_id = node.get('id', f'''node{i}''')
        node_type = node.get('type', 'state')
        node_content = generate_node_content(node.get('content', { }))
        pos_str = generate_node_position(node)
        options = [
            node_type]
        if pos_str:
            options.append(pos_str)
        text_width = node.get('text_width')
        if text_width:
            options.append(f'''text width={text_width}''')
        anchor = node.get('anchor')
        if anchor:
            options.append(f'''anchor={anchor}''')
        opts_joined = ', '.join(options)
        content.append(f'''  \\node[{opts_joined}] ({node_id}) {{''')
        content.append(f'''    {node_content}''')
        content.append('  };')
    content.append('  \\path')
    for idx, edge in enumerate(edges):
        from_node = edge.get('from', '')
        to_node = edge.get('to', '')
        if edge.get('loop'):
            loop_dir = edge['loop']
            labels = edge.get('labels', [])
            label_tex = ''
            for lbl in labels:
                pos = lbl.get('position', 'above')
                txt = lbl.get('text', '')
                label_tex += f'''node[anchor=north,{pos}]{{{txt}}} '''
            if loop_dir == 'below':
                pass
            elif loop_dir == 'above':
                pass
            
            anchor = 'east'
            line_end = ';' if idx == len(edges) - 1 else ''
            content.append(f'''    ({from_node}.{anchor}) edge[loop {loop_dir}] {label_tex} ({to_node}.{anchor}){line_end}''')
            continue
        bend = edge.get('bend', '')
        from_anchor = ''
        to_anchor = ''
        if 'left' in bend:
            from_anchor = '.east'
            to_anchor = '.north'
        elif 'right' in bend:
            from_anchor = '.west'
            to_anchor = '.north'
        else:
            from_anchor = '.south'
            to_anchor = '.north'
        edge_path = f'''({from_node}{from_anchor}) '''
        edge_op = f'''edge[bend {bend}]''' if bend else 'edge'
        labels = edge.get('labels', [])
        label_tex = ''
        for lbl in labels:
            pos = lbl.get('position', 'above')
            txt = lbl.get('text', '')
            label_tex += f'''node[{pos}]{{{txt}}} '''
        line_end = ';' if idx == len(edges) - 1 else ''
        content.append(f'''    {edge_path} {edge_op} {label_tex} ({to_node}{to_anchor}){line_end}''')
    content.append(';')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

