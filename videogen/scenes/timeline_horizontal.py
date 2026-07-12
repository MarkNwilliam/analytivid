'''
Scene: Horizontal Timeline (v2 — Fully Hardened)
- Auto-scaling width and font size based on event count
- Wikimedia/URL image support (auto-downloads to temp dir)
- Color-coded alternating event markers
- auto_split_timeline() utility for long timelines
- Predictive "OR" logic for AI-generated keys
'''
from typing import Dict, List, Any, Optional
import os

# Use the centralised image resolver / wiki search engine
from .wiki_image_search import resolve_image, search_wiki_image

# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                    ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                    ('}','\\}'),('~','\\textasciitilde{}'),
                    ('^','\\textasciicircum{}')]
    for char, rep in replacements:
        text = text.replace(char, rep)
    return text


# ------------------------------------------------------------------
# Auto-split utility (call BEFORE building the slide list)
# ------------------------------------------------------------------
def auto_split_timeline(slide: dict, max_per_slide: int = 5) -> list:
    '''
    If a timeline slide has more events than max_per_slide,
    split it into multiple slides automatically.
    Returns list of slide dicts (1 if no split needed, N if split).
    '''
    data = slide.get('content', {})
    events = data.get('events', [])
    if len(events) <= max_per_slide:
        return [slide]
    
    chunks, i = [], 0
    while i < len(events):
        chunk = events[i:i + max_per_slide]
        new_slide = {
            **slide,
            'title': slide.get('title', 'Timeline') + f' (Part {len(chunks)+1})',
            'content': {**data, 'events': chunk,
                        'part': len(chunks)+1,
                        'total_parts': (len(events) + max_per_slide - 1) // max_per_slide}
        }
        chunks.append(new_slide)
        i += max_per_slide
    return chunks

# ------------------------------------------------------------------
# Generator
# ------------------------------------------------------------------

from .design_system import get_color_at

def _get_marker_color(i):
    color = get_color_at(i)
    return f'{color}!15'

def generate_timeline_horizontal(slide=None):
    '''Generate a scalable horizontal timeline diagram scene.'''
    data = slide.get('content', {})
    events = data.get('events', [])
    part = data.get('part', None)
    total_parts = data.get('total_parts', None)
    has_images = any(e.get('image') for e in events)

    num_events = len(events)
    if num_events == 0:
        return ['\\begin{center}\\textit{No timeline events.}\\end{center}']

    # --- Auto-scale dimensions ---
    # Max events per slide: 6 (enforced by auto_split_timeline upstream)
    # Width scales with event count
    timeline_width = min(12.0, max(5.0, num_events * 2.2))
    spacing = timeline_width / max(1, num_events - 1) if num_events > 1 else 0

    # Font size and box width adapt to density
    if num_events >= 5:
        font_cmd = '\\tiny'
        box_width = '2.0cm'
        y_base = 2.2
    elif num_events >= 3:
        font_cmd = '\\scriptsize'
        box_width = '2.4cm'
        y_base = 2.5
    else:
        font_cmd = '\\small'
        box_width = '3.0cm'
        y_base = 3.0

    img_height = 1.5 if has_images else 0
    total_img_offset = (img_height + 0.3) if has_images else 0

    content = []
    content.append('\\begin{center}')
    # Part indicator
    if part is not None:
        content.append(f'\\begin{{center}}\\footnotesize\\sffamily\\textcolor{{gray}}{{Part {part} of {total_parts}}}\\end{{center}}')
        content.append('\\vspace{2pt}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.82\\textheight, keepaspectratio}')
    content.append('\\begin{tikzpicture}[>=stealth, thick,')
    content.append(f'    axis/.style={{ultra thick, gray!50, ->}},')
    content.append(f'    tick/.style={{draw, circle, inner sep=2pt, fill=primary, text=white, font={font_cmd}\\bfseries}},')
    content.append(f'    event_box/.style={{rectangle, draw=primary!30, rounded corners=4pt, inner sep=4pt, text width={box_width}, align=center}},')
    content.append(f'    image_box/.style={{rectangle, draw=gray!30, inner sep=1pt, fill=white}}')
    content.append('  ]')

    # Main axis
    content.append(f'  \\draw[axis] (-0.3,0) -- ({timeline_width + 0.8}, 0);')

    for i, event in enumerate(events):
        x = i * spacing
        # Predictive: Support 'date', 'year', 'time'
        date  = escape_latex(event.get('date') or event.get('year') or event.get('time', ''))
        # Predictive: Support 'label', 'title', 'name'
        label = escape_latex(event.get('label') or event.get('title') or event.get('name', ''))
        # Predictive: Support 'desc', 'description', 'explanation'
        desc  = escape_latex(event.get('desc') or event.get('description') or event.get('explanation', ''))
        img_src = event.get('image', '')

        # Alternating position
        is_top = (i % 2 == 0)
        y_sign = 1 if is_top else -1
        y_offset = y_base * y_sign
        box_color = _get_marker_color(i)

        # Tick on axis
        content.append(f'  \\node[tick] at ({x:.2f}, 0) {{{i+1}}};')

        # Connector line
        content.append(f'  \\draw[gray!40, thin] ({x:.2f}, 0.12) -- ({x:.2f}, {y_offset * 0.45:.2f});')

        # Event Box
        box_content = f'\\textbf{{{date}}}\\\\ {{{font_cmd} {label}}}'
        if desc:
            box_content += f'\\\\ {{\\tiny {desc}}}'
        content.append(f'  \\node[event_box, fill={box_color}] (eb{i}) at ({x:.2f}, {y_offset:.2f}) {{{box_content}}};')

        # Image handling — graceful: if fails, just show text (no placeholder)
        local_img = None
        if img_src:
            local_img = resolve_image(img_src)
            # If image specified as keyword (no URL/path), try wiki search
            if not local_img and not img_src.startswith('http') and not os.path.exists(img_src):
                local_img = search_wiki_image(img_src)

        if local_img:
            img_y = y_offset + ((img_height + 0.5) * y_sign)
            content.append(
                f'  \\node[image_box] at ({x:.2f}, {img_y:.2f}) '
                f'{{\\includegraphics[width=2.2cm, height={img_height}cm, keepaspectratio]{{{local_img}}}}};'
            )
        # If no image: layout stays same but image slot is simply empty

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
