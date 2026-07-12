'''
Scene: Fishbone Diagram (Ishikawa) — v2 Hardened
- True proportional bone vector geometry (causes placed along bone direction)
- Dynamic spine length based on category count
- Color-coded categories with a curated palette
- Adaptive cause font size based on quantity
- Predictive "OR" logic for AI-generated keys
'''
from typing import Dict, List, Any
import math

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                    ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                    ('}','\\}'),('~','\\textasciitilde{}')]
    for char, rep in replacements:
        text = text.replace(char, rep)
    return text

from .design_system import get_color_at

def _get_cat_colors(i):
    color = get_color_at(i)
    return f'{color}!15', f'{color}!60'

def generate_fishbone(slide=None):
    '''Generate a Fishbone (Ishikawa) diagram scene.'''
    data = slide.get('content', {})
    # Predictive: Support 'effect', 'result', 'problem', 'goal'
    effect = escape_latex(data.get('effect') or data.get('result') or data.get('problem') or data.get('goal', 'Problem Statement'))
    categories = data.get('categories', [])

    num_cats  = len(categories)
    top_cats  = categories[::2]   # even indices → above spine
    bot_cats  = categories[1::2]  # odd  indices → below spine

    # Dynamic spine length: at least 8, grows with more categories
    n_side = max(len(top_cats), len(bot_cats), 1)
    spine_len = max(8.0, n_side * 3.5)

    # Max causes across all categories → adapt font
    # Predictive: Support 'causes', 'items', 'labels'
    max_causes = 1
    for c in categories:
        causes = c.get('causes') or c.get('items') or c.get('labels') or []
        max_causes = max(max_causes, len(causes))
    
    cause_font = '\\tiny' if max_causes > 5 else ('\\scriptsize' if max_causes > 3 else '\\footnotesize')

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[>=stealth, thick,')
    content.append('    spine/.style={ultra thick, blue!60!black, ->},')
    content.append(f'    cause/.style={{font={cause_font}\\sffamily, align=center, text width=2.2cm}},')
    content.append('    effect_box/.style={rectangle, draw=red!60, ultra thick, fill=red!10,')
    content.append('        minimum width=3cm, minimum height=1.2cm, font=\\bfseries\\sffamily, align=center}')
    content.append('  ]')

    # Spine
    content.append(f'  \\draw[spine] (0,0) -- ({spine_len:.1f},0);')
    content.append(f'  \\node[effect_box] at ({spine_len + 2.0:.1f}, 0) {{{effect}}};')

    def draw_bone(i, cat, side, total_side):
        '''
        Draw one bone (category branch) on given side (+1 top / -1 bottom).
        Uses true vector geometry so sub-bones are perpendicular to bone line.
        '''
        # Predictive: Support 'name', 'title', 'label'
        cat_name = escape_latex(cat.get('name') or cat.get('title') or cat.get('label', 'Category'))
        # Predictive: Support 'causes', 'items', 'labels'
        causes   = cat.get('causes') or cat.get('items') or cat.get('labels') or []
        
        fill_c, draw_c = _get_cat_colors(categories.index(cat))

        # Root attachment on spine: evenly spaced
        x0 = (i + 0.5) * (spine_len / total_side)
        y0 = 0.0

        # Bone endpoint: 45-degree diagonal toward effect
        bone_len = 3.0
        angle_deg = 45.0 * side  # +45 above, -45 below
        angle_rad = math.radians(angle_deg)
        dx = bone_len * math.cos(angle_rad)
        dy = bone_len * math.sin(angle_rad)
        x1 = x0 + dx
        y1 = y0 + dy

        # Bone line
        content.append(f'  \\draw[thick, {draw_c}] ({x0:.2f},{y0:.2f}) -- ({x1:.2f},{y1:.2f});')
        # Category label at bone tip
        anchor = 'south west' if side > 0 else 'north west'
        content.append(f'  \\node[font=\\sffamily\\small\\bfseries, fill={fill_c}, '
                       f'draw={draw_c}, rounded corners=3pt, inner sep=3pt, anchor={anchor}] '
                       f'at ({x1:.2f},{y1:.2f}) {{{cat_name}}};')

        # Sub-bones: perpendicular to spine (horizontal) off the bone
        # We space them evenly along the bone direction
        n = len(causes)
        if n == 0: return
        step = bone_len / (n + 1)
        for j, cause in enumerate(causes):
            c_text = escape_latex(cause)
            t = (j + 1) * step / bone_len   # parametric [0,1] along bone
            cx = x0 + t * dx
            cy = y0 + t * dy
            # Sub-bone goes horizontally left (toward head)
            sub_len = 1.2
            content.append(f'  \\draw[{draw_c}!60] ({cx:.2f},{cy:.2f}) -- ({cx-sub_len:.2f},{cy:.2f});')
            content.append(f'  \\node[cause, anchor=east] at ({cx-sub_len:.2f},{cy:.2f}) {{{c_text}}};')

    for i, cat in enumerate(top_cats):
        draw_bone(i, cat, +1, n_side)
    for i, cat in enumerate(bot_cats):
        draw_bone(i, cat, -1, n_side)

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
