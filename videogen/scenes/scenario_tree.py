'''
Scene 29: Scenario Tree
Generates professional scenario tree diagrams using TikZ.
Features:
- Recursive tree structure (root -> branches -> scenarios)
- Multi-outcome nodes using TikZ rectangle split
- Sloped labels on edges
- Professional shading and styling
'''
from typing import Dict, List, Any

def generate_scenario_node(scenario = None):
    '''Generate a TikZ node with rectangle split for multiple outcomes.'''
    title = scenario.get('scenario_title', 'Scenario')
    outcomes = scenario.get('outcomes', [])
    if not outcomes:
        return f'''node [punkt] {{{title}}}'''
    
    # Fix: len(outcomes) instead of None(outcomes)
    parts_count = len(outcomes) + 1
    node_content = f'''\\textbf{{{title}}}'''
    part_names = [
        'second',
        'third',
        'fourth',
        'fifth',
        'sixth']
    for idx, outcome in enumerate(outcomes):
        part_name = part_names[idx] if idx < len(part_names) else f'''part{idx + 2}'''
        node_content += f'''\n            \\nodepart{{{part_name}}}\n            {outcome}'''
    return f'''node [punkt, rectangle split, rectangle split parts={parts_count}] {{\n            {node_content}\n        }}'''


def generate_child_nodes(scenarios = None, level = 1):
    '''Recursively generate child nodes for all scenarios.'''
    children = []
    for i, scenario in enumerate(scenarios or []):
        branch_label = scenario.get('branch_label', f'''Path {i + 1}''')
        sub_scenarios = scenario.get('sub_scenarios', [])
        label_position = 'below' if i == 0 else 'above'
        
        node_part = generate_scenario_node(scenario)
        
        child_str = f'child {{ {node_part}'
        if sub_scenarios:
            child_str += '\n    ' + generate_child_nodes(sub_scenarios, level + 1)
        
        child_str += f'''
            edge from parent
            node [kant, {label_position}] {{{branch_label}}}
        }}'''
        children.append(child_str)
    return '\n    '.join(children)


def generate_scenario_tree(slide = None):
    '''Generate Scenario Tree scene.'''
    data = slide.get('content', { })
    root_node = data.get('root_node', 'Start')
    scenarios = data.get('scenarios', [])
    children_latex = generate_child_nodes(scenarios)
    content = [
        '\\begin{center}',
        '\\begin{adjustbox}{max width=0.98\\textwidth, max height=0.85\\textheight, keepaspectratio}',
        '\\begin{tikzpicture}[',
        '    grow=right,',
        '    level 1/.style={sibling distance=3.8cm, level distance=5.2cm},',
        '    level 2/.style={sibling distance=3.8cm, level distance=6.7cm},',
        '    edge from parent/.style={very thick, draw=blue!40!black!60,',
        '        shorten >=5pt, shorten <=5pt},',
        '    edge from parent path={(\\tikzparentnode.east) -- (\\tikzchildnode.west)},',
        '    kant/.style={text width=2cm, text centered, sloped, font=\\scriptsize},',
        '    every node/.style={text ragged, inner sep=2mm},',
        '    punkt/.style={rectangle, rounded corners, shade, top color=white,',
        '    bottom color=blue!50!black!20, draw=blue!40!black!60, very thick, font=\\footnotesize}',
        '    ]',
        f'\\node[punkt, text width=5.5em] {{{root_node}}}',
        f'    {children_latex};',
        '\\end{tikzpicture}',
        '\\end{adjustbox}',
        '\\end{center}'
    ]
    return content
