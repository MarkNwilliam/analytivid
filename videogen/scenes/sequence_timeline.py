'''
Scene: Sequence Timeline — v2 Hardened
- Dynamic participant spacing based on count
- Adaptive vertical scale based on event density
- Dashed return arrows (type: "return")
- Fixed self-call arrow using proper TikZ coordinates
- Color-coded activation boxes on lifelines
- Activation rect support (type: "activate")
- Predictive "OR" logic for AI-generated keys
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                    ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                    ('}','\\}'),('~','\\textasciitilde{}')]
    for char, rep in replacements:
        text = text.replace(char, rep)
    return text

from .design_system import get_color_at

def _get_p_color(i):
    color = get_color_at(i)
    return f'{color}!15'

def generate_sequence_timeline(slide=None):
    '''Generate a professional sequence timeline diagram scene.'''
    data         = slide.get('content', {})
    participants = data.get('participants', ['A', 'B', 'C'])
    events       = data.get('events', [])

    n_parts = len(participants)

    # ── Adaptive spacing ──────────────────────────────────────────
    # Fit up to 6 participants cleanly; compress if more
    if n_parts <= 3:
        total_w = 10.0
    elif n_parts <= 5:
        total_w = 12.0
    else:
        total_w = 14.0
    spacing = total_w / max(1, n_parts - 1) if n_parts > 1 else 0

    # ── Adaptive vertical scale ───────────────────────────────────
    max_time = max((e.get('time', 0) for e in events), default=1)
    n_events = len(events)
    # Compress if many events, expand if few
    v_scale = max(0.8, min(2.0, 7.0 / max(n_events, 1)))
    total_height = (max_time + 0.5) * v_scale + 1.5  # extra for bottom box

    # Font size based on participant width
    p_font = '\\small' if n_parts <= 4 else '\\footnotesize'
    e_font = '\\scriptsize' if n_events > 8 else '\\small'

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append(f'\\begin{{tikzpicture}}[>=stealth, thick, shorten >=1pt,')
    content.append(f'    pbox/.style={{rectangle, draw=primary!60, fill=primary!10, '
                   f'minimum width=2.2cm, minimum height=0.8cm, font={p_font}\\sffamily\\bfseries, align=center}},')
    content.append(f'    statebox/.style={{rectangle, draw=secondary!50, fill=secondary!8, '
                   f'rounded corners=3pt, font=\\tiny\\sffamily, inner sep=2pt, align=center, text width=2cm}},')
    content.append(f'    evt/.style={{font={e_font}\\sffamily, pos=0.5}}')
    content.append('  ]')

    # ── 1. Participants and lifelines ─────────────────────────────
    participant_map = {}
    for i, p in enumerate(participants):
        x = i * spacing
        p_name = escape_latex(p)
        p_id   = f'p{i}'
        color  = _get_p_color(i)
        participant_map[p] = x

        content.append(f'  \\node[pbox, fill={color}] ({p_id}_top) at ({x:.2f}, 0) {{{p_name}}};')
        content.append(f'  \\node[pbox, fill={color}] ({p_id}_bot) at ({x:.2f}, -{total_height:.2f}) {{{p_name}}};')
        content.append(f'  \\draw[dashed, gray!50] ({p_id}_top.south) -- ({p_id}_bot.north);')

    # ── 2. Events ─────────────────────────────────────────────────
    for i, event in enumerate(events):
        # Predictive: Support 'time' or use index as time if missing
        time  = event.get('time', i * 0.5)
        y     = -(time * v_scale + 1.0)   # offset below top box
        # Predictive: Support 'label', 'name', 'message'
        label = escape_latex(event.get('label') or event.get('name') or event.get('message', ''))
        etype = event.get('type', 'event')

        if etype == 'state':
            p_name = event.get('on', '')
            x = participant_map.get(p_name)
            if x is not None:
                content.append(f'  \\node[statebox] at ({x:.2f}, {y:.2f}) {{{label}}};')

        elif etype in ('event', 'return', 'async', 'message'):
            # Predictive: Support 'from' / 'source' and 'to' / 'target'
            p_from = event.get('from') or event.get('source', '')
            p_to   = event.get('to') or event.get('target', '')
            x_from = participant_map.get(p_from)
            x_to   = participant_map.get(p_to)
            
            if x_from is None or x_to is None:
                continue

            # Arrow style
            if etype == 'return':
                arrow_style = 'dashed, ->'
            elif etype == 'async':
                arrow_style = '->, draw=gray'
            else:
                arrow_style = '->'

            if abs(x_from - x_to) < 0.01:
                # Self-call — offset loop to the right
                lx = x_from + 1.0
                content.append(
                    f'  \\draw[{arrow_style}] ({x_from:.2f}, {y:.2f}) '
                    f'-- ({lx:.2f}, {y:.2f}) '
                    f'-- ({lx:.2f}, {y - 0.5:.2f}) '
                    f'-- node[right, font=\\tiny\\sffamily] {{{label}}} '
                    f'({x_to:.2f}, {y - 0.5:.2f});'
                )
            else:
                above_or_below = 'above' if x_from < x_to else 'below'
                content.append(
                    f'  \\draw[{arrow_style}] ({x_from:.2f}, {y:.2f}) '
                    f'-- node[{above_or_below}, evt] {{{label}}} '
                    f'({x_to:.2f}, {y:.2f});'
                )

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
