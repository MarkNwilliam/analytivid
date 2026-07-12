'''
Scene: State Machine — v2 Hardened
- Supports "initial" state with arrow-from-nowhere
- Supports "final/accepting" state (double circle drawn manually)
- Handles positive AND negative bend values (bend right)
- State type: "normal", "initial", "final", "start_final"
- Auto layout fallback if no positions given (circular arrangement)
- Distinct color coding per state type
- Predictive "OR" logic for AI-generated keys
'''
import math
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                    ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                    ('}','\\}'),('~','\\textasciitilde{}')]
    for char, rep in replacements:
        text = text.replace(char, rep)
    return text

def _auto_layout(states):
    '''Distribute states in a circle if no positions given.'''
    n = len(states)
    radius = max(2.5, n * 0.7)
    for i, s in enumerate(states):
        if not s.get('position'):
            angle = 2 * math.pi * i / n - math.pi / 2
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            s['position'] = f'at ({x:.2f},{y:.2f})'
    return states

def generate_state_machine(slide=None):
    '''Generate a professional state machine diagram scene.'''
    data        = slide.get('content', {})
    states      = data.get('states', [])
    transitions = data.get('transitions', [])

    # Fill in auto-layout if missing positions
    states = _auto_layout(states)

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[>=stealth, thick,')
    content.append('    normal/.style={circle, draw=primary!60, fill=primary!10, minimum size=2cm,')
    content.append('        font=\\sffamily\\small\\bfseries, align=center, inner sep=2pt},')
    content.append('    initial_s/.style={normal, draw=secondary!60, fill=secondary!10},')
    content.append('    final_s/.style={normal, draw=accent!60, fill=accent!10, double, double distance=2pt},')
    content.append('    start_final/.style={final_s, draw=secondary!60, fill=secondary!10},')
    content.append('    ev/.style={font=\\scriptsize\\sffamily, auto, text=black, shorten >=2pt, shorten <=2pt}')
    content.append('  ]')

    state_ids = {}
    for i, state in enumerate(states):
        # Predictive: Support 'id', 'name', 'label' for lookup
        s_id   = str(state.get('id') or state.get('name') or state.get('label') or f's{i}')
        # Predictive: Support 'label', 'name', 'title'
        label  = escape_latex(state.get('label') or state.get('name') or state.get('title', 'State'))
        stype  = state.get('type', 'normal')
        pos    = state.get('position', f'at ({i*4}, 0)')
        state_ids[s_id] = True

        # Map type to style
        style_map = {
            'normal':     'normal',
            'initial':    'initial_s',
            'final':      'final_s',
            'start_final':'start_final',
            'accepting':  'final_s',
        }
        style = style_map.get(stype, 'normal')
        content.append(f'  \\node[{style}] ({s_id}) {pos} {{{label}}};')

        # Initial arrow (from invisible dot)
        if stype in ('initial', 'start_final'):
            content.append(f'  \\coordinate (init_{s_id}) [left=0.8cm of {s_id}];')
            content.append(f'  \\draw[->, thick, green!70!black] (init_{s_id}) -- ({s_id});')

    for trans in transitions:
        # Predictive: Support 'from' / 'source' and 'to' / 'target'
        f_id  = str(trans.get('from') or trans.get('source', ''))
        t_id  = str(trans.get('to') or trans.get('target', ''))
        # Predictive: Support 'label', 'name', 'event'
        label = escape_latex(trans.get('label') or trans.get('name') or trans.get('event', ''))
        bend  = str(trans.get('bend', '0'))
        loop_dir = trans.get('loop', '')  # e.g. "above", "below", "left", "right"

        if f_id == t_id or loop_dir:
            direction = loop_dir or 'above'
            content.append(
                f'  \\draw[ev, ->] ({f_id}) edge[loop {direction}] node {{{label}}} ({t_id});'
            )
        else:
            try:
                b_val = float(bend)
            except ValueError:
                b_val = 0
            if b_val > 0:
                bend_str = f'bend left={abs(b_val):.0f}'
            elif b_val < 0:
                bend_str = f'bend right={abs(b_val):.0f}'
            else:
                bend_str = ''
            content.append(
                f'  \\draw[ev, ->] ({f_id}) edge[{bend_str}] node {{{label}}} ({t_id});'
            )

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
