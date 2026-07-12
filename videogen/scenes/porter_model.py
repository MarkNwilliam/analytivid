# Source Generated with Decompyle++
# File: porter_model.cpython-312.pyc (Python 3.12)

'''
Scene 27: Porter Model (Five Forces)
Replicates the "Five Forces" diagram style by Charles-Axel Dein.
Features a fixed 5-node layout with optional 6th node and comment nodes.
'''
from typing import Dict, List, Any

def generate_porter_model(slide = None):
    '''Generate Porter Model (Five Forces) scene.'''
    data = slide.get('content', { })
    forces_raw = data.get('forces', { })
    
    def format_comments(comments = None):
        if not comments:
            return ''
        return '\\\\'.join(comments)

    # Handle both dict and list formats
    if isinstance(forces_raw, list):
        force_map = {}
        for f in forces_raw:
            name = f.get('name', '').lower()
            force_map[name] = {'title': f.get('name', name), 'comments': [f.get('level', ''), f.get('description', '')]}
        forces = force_map
    else:
        forces = forces_raw

    rivalry = forces.get('rivalry', forces.get('Rivalry', {
        'title': 'Rivalry among existing competitors',
        'comments': [] }))
    subs = forces.get('substitutes', forces.get('Threat of substitutes', {
        'title': 'Threat of substitutes',
        'comments': [] }))
    suppliers = forces.get('suppliers', forces.get('Bargaining power of suppliers', {
        'title': 'Bargaining power of suppliers',
        'comments': [] }))
    buyers = forces.get('buyers', forces.get('Bargaining power of buyers', {
        'title': 'Bargaining power of users',
        'comments': [] }))
    entrants = forces.get('entrants', forces.get('Threat of new entrants', {
        'title': 'Threat of new entrants',
        'comments': [] }))
    policies = forces.get('policies', None)
    content = [
        '\\begin{center}']
    content.append('\\begin{adjustbox}{max width=0.98\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[')
    content.append('    node distance = 1cm, auto, font=\\footnotesize,')
    content.append('    comment/.style={rectangle, inner sep=5pt, text width=3.5cm, node distance=0.25cm, font=\\scriptsize\\sffamily, align=left},')
    content.append('    force/.style={rectangle, draw, fill=black!10, inner sep=5pt, text width=3.8cm, text centered, minimum height=1.2cm, font=\\bfseries\\footnotesize\\sffamily, rounded corners=2pt}')
    content.append(']')
    content.append(f'''  \\node [force] (rivalry) {{{rivalry['title']}}};''')
    content.append(f'''  \\node [force, above=1.5cm of rivalry] (substitutes) {{{subs['title']}}};''')
    content.append(f'''  \\node [force, left=1.2cm of rivalry] (suppliers) {{{suppliers['title']}}};''')
    content.append(f'''  \\node [force, right=1.2cm of rivalry] (users) {{{buyers['title']}}};''')
    content.append(f'''  \\node [force, below=2cm of rivalry] (entrants) {{{entrants['title']}}};''')
    if policies:
        style = 'force, scale=0.85, text width=3.2cm'
        if policies.get('style') == 'dashed':
            style += ', dashed'
        content.append(f'''  \\node [{style}, left=1cm of substitutes] (state) {{{policies['title']}}};''')
    content.append(f'''  \\node [comment, below=0.2cm of rivalry] (comment-rivalry) {{{format_comments(rivalry.get('comments', []))}}};''')
    content.append(f'''  \\node [comment, below=0.1cm of suppliers] {{{format_comments(suppliers.get('comments', []))}}};''')
    content.append(f'''  \\node [comment, right=0.1cm of substitutes] {{{format_comments(subs.get('comments', []))}}};''')
    content.append(f'''  \\node [comment, below=0.1cm of users] {{{format_comments(buyers.get('comments', []))}}};''')
    content.append(f'''  \\node [comment, right=0.1cm of entrants] {{{format_comments(entrants.get('comments', []))}}};''')
    if policies:
        content.append(f'''  \\node [comment, text width=3cm, below=0.1cm of state] {{{format_comments(policies.get('comments', []))}}};''')
    content.append('  \\path[->, thick, >=stealth]')
    content.append('    (substitutes) edge (rivalry)')
    content.append('    (suppliers) edge (rivalry)')
    content.append('    (users) edge (rivalry)')
    content.append('    (entrants) edge (comment-rivalry);')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

