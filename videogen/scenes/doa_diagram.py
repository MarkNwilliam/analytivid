'''
Scene 17: Direction-of-Arrival (DoA) Diagram
Template-based matrix layout with decision/block nodes and legend tables.
'''
from typing import Dict, List, Any

def generate_doa_diagram(slide = None):
    '''Generate DoA Diagram scene.'''
    data = slide.get('content', { })
    input_var = data.get('input', '$\\mathbf{X}$')
    output_var = data.get('output', '$\\hat{x}(t)$')
    nodes = data.get('nodes', { })
    edge_labels = data.get('edge_labels', { })
    identification = data.get('identification', '$\\mathbf{i}$')
    subproc = data.get('subprocedures', { })
    variables = data.get('variables', { })
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture} [')
    content.append('    auto,')
    content.append('    decision/.style = { diamond, draw=blue, thick, fill=blue!20, text width=5em, text badly centered, inner sep=1pt, rounded corners },')
    content.append('    block/.style    = { rectangle, draw=blue, thick, fill=blue!20, text width=10em, text centered, rounded corners, minimum height=2em },')
    content.append('    line/.style     = { draw, thick, ->, shorten >=2pt },')
    content.append('  ]')
    content.append('  \\matrix [column sep=5mm, row sep=10mm] {')
    content.append(f'''                    & \\node [text centered] (x) {{{input_var}}};            & \\\\''')
    content.append('                    & \\node (null1) {};                                    & \\\\')
    content.append(f'''                    & \\node [block] (doa) {{{nodes.get('doa', '')}}}; & \\\\''')
    content.append(f'''    \\node(null3){{}}; & \\node [decision] (uiddes) {{{nodes.get('uiddes', '')}}};''')
    content.append(f'''                                  & \\node[text centered](tra){{{identification}}}; \\\\''')
    content.append(f'''                    & \\node [block] (track) {{{nodes.get('track', '')}}}; & \\\\''')
    content.append(f'''                    & \\node [block] (pesos) {{{nodes.get('pesos', '')}}}; & \\\\''')
    content.append(f'''                    & \\node [block] (filtrado) {{{nodes.get('filtrado', '')}}}; & \\\\''')
    content.append(f'''                    & \\node [text centered] (xf) {{{output_var}}};          & \\\\''')
    content.append('  };')
    
    # Pre-calculate labels to avoid backslashes in f-strings
    doa_to_uid_lbl = edge_labels.get('doa_to_uid', 'DoAs')
    uid_no_lbl = edge_labels.get('uid_no', 'no')
    uid_to_track_lbl = edge_labels.get('uid_to_track', 'DoA')
    track_to_pesos_lbl = edge_labels.get('track_to_pesos', 'DoA$_{\\mathrm{T}}$')
    pesos_to_filtrado_lbl = edge_labels.get('pesos_to_filtrado', '\\textbf{w}')
    
    content.append('  \\begin{scope} [every path/.style=line]')
    content.append('    \\path (x)        --    (doa);')
    content.append(f'''    \\path (doa)      --    node [near start] {{{doa_to_uid_lbl}}} (uiddes);''')
    content.append('    \\path (tra)      --    (uiddes);')
    content.append(f'''    \\path (uiddes)   --++  (-3,0) node [near start] {{{uid_no_lbl}}} |- (null1);''')
    content.append(f'''    \\path (uiddes)   --    node [near start] {{{uid_to_track_lbl}}} (track);''')
    content.append(f'''    \\path (track)    --    node [near start] {{{track_to_pesos_lbl}}} (pesos);''')
    content.append(f'''    \\path (pesos)    --    node [near start] {{{pesos_to_filtrado_lbl}}} (filtrado);''')
    content.append('    \\path (filtrado) --    (xf);')
    content.append('  \\end{scope}')
    content.append('  \\node (leyend) at (7.5, 5){')
    content.append('    \\begin{tabular}{>{\\sffamily}l@{: }l}')
    content.append(f'''      \\multicolumn{{2}}{{c}}{{\\textbf{{{subproc.get('title', 'subprocedures')}}}}} \\\\''')
    for item in subproc.get('items', []):
        content.append(f'''      {item[0]} & {item[1]}     \\\\''')
    content.append('    \\end{tabular}')
    content.append('  };')
    content.append('  \\node (leyend) at (7, 0){')
    content.append('    \\begin{tabular}{l@{: }l}')
    content.append(f'''      \\multicolumn{{2}}{{c}}{{\\textbf{{{variables.get('title', 'variables')}}}}}              \\\\''')
    for item in variables.get('items', []):
        content.append(f'''      {item[0]}                       & {item[1]}    \\\\''')
    content.append('      \\end{tabular}')
    content.append('  };')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
