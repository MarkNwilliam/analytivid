'''
Scene: Layered Stack — v3
- Fixed xcolor nested ! mixing bug (uses \colorlet)
- Dynamic layer height and spacing based on count
- Adaptive font sizes and text widths
- Description truncation for overflow prevention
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

def generate_layered_stack(slide=None):
    data   = slide.get('content', {})
    layers = data.get('layers', [])

    n = len(layers)
    if n == 0:
        return ['\\begin{center}\\textit{No layers defined.}\\end{center}']

    # ── Adaptive geometry ─────────────────────────────────────────
    if n <= 3:
        layer_h, gap = 0.8, 0.4
    elif n <= 5:
        layer_h, gap = 0.7, 0.35
    elif n <= 8:
        layer_h, gap = 0.55, 0.25
    else:
        layer_h, gap = 0.42, 0.18

    step   = layer_h + gap
    offset = 0.4
    w      = 6.0

    # ── Adaptive fonts ────────────────────────────────────────────
    if n <= 4:
        title_font, desc_font = '\\normalsize', '\\scriptsize'
        desc_width = '4.5cm'
    elif n <= 8:
        title_font, desc_font = '\\small', '\\tiny'
        desc_width = '4.0cm'
    else:
        title_font, desc_font = '\\footnotesize', '\\tiny'
        desc_width = '3.5cm'

    # ── Truncate long descriptions ────────────────────────────────
    max_desc_len = 60 if n <= 4 else 40 if n <= 8 else 25

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[>=stealth]')

    # ── Pre-define colors via \colorlet to avoid nested ! mixing ──
    for i in range(n):
        base = get_color_at(i)
        cl_name = f'layer{i}'
        content.append(f'\\colorlet{{{cl_name}_fill}}{{{base}!20}}')
        content.append(f'\\colorlet{{{cl_name}_draw}}{{{base}!50}}')
        content.append(f'\\colorlet{{{cl_name}_side}}{{{base}!80!black}}')

    for i, layer in enumerate(layers):
        title = escape_latex(layer.get('title') or layer.get('name') or layer.get('label', f'Layer {i+1}'))
        desc  = layer.get('desc') or layer.get('description') or layer.get('explanation', '')
        # Truncate long descriptions
        if len(desc) > max_desc_len:
            desc = desc[:max_desc_len - 3] + '...'
        desc = escape_latex(desc)
        badge = escape_latex(str(layer.get('badge', '')))

        y = i * step
        cl = f'layer{i}'

        bl = f'(0, {y:.3f})'
        br = f'({w:.1f}, {y:.3f})'
        tr = f'({w + offset:.3f}, {y + layer_h + offset:.3f})'
        tl = f'({offset:.3f}, {y + layer_h + offset:.3f})'
        content.append(
            f'  \\fill[{cl}_fill, draw={cl}_draw] {bl} -- {br} -- {tr} -- {tl} -- cycle;'
        )

        rf_bl = f'({w:.1f}, {y:.3f})'
        rf_br = f'({w + offset:.3f}, {y + offset:.3f})'
        rf_tr = f'({w + offset:.3f}, {y + layer_h + offset:.3f})'
        rf_tl = f'({w:.1f}, {y + layer_h:.3f})'
        content.append(
            f'  \\fill[{cl}_side, draw={cl}_draw] {rf_bl} -- {rf_br} -- {rf_tr} -- {rf_tl} -- cycle;'
        )

        cx = (w + offset) / 2.0
        cy = y + layer_h / 2.0 + offset / 2.0
        content.append(
            f'  \\node[font={title_font}\\sffamily\\bfseries, text width={w - 0.5:.1f}cm, align=center]'
            f' at ({cx:.2f}, {cy:.2f}) {{{title}}};'
        )

        if badge:
            content.append(
                f'  \\node[font=\\tiny\\bfseries, fill=white, draw={cl}_draw, '
                f'inner sep=1pt, rounded corners=2pt] at ({offset/2:.2f}, {cy:.2f}) {{{badge}}};'
            )

        if desc:
            content.append(
                f'  \\draw[->, gray!50, dashed] ({w + offset:.3f}, {cy:.2f}) -- ({w + offset + 1.2:.3f}, {cy:.2f});'
            )
            content.append(
                f'  \\node[anchor=west, font={desc_font}\\sffamily, text=gray!70, '
                f'text width={desc_width}, align=left] at ({w + offset + 1.3:.3f}, {cy:.2f}) {{{desc}}};'
            )

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
