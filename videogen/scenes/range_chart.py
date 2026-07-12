'''
Scene: Range Chart
Displays categories with their associated ranges in a clean, color-coded
stacked column layout. Perfect for:
- HTTP status codes (1xx, 2xx, 3xx, 4xx, 5xx)
- Grading scales (A = 90-100, B = 80-89, etc.)
- Temperature zones, BMI ranges, port numbers, etc.
'''
from typing import Dict, List


def latex_escape_text(text):
    """Escape LaTeX special chars."""
    if text is None:
        return ""
    replacements = {
        '&': '\\&',
        '%': '\\%',
        '#': '\\#',
        '_': '\\_',
        '~': '\\textasciitilde{}',
        '^': '\\textasciicircum{}'
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text


def generate_range_chart(slide=None):
    '''
    Generate a range chart scene.

    Expected JSON content structure:
    {
        "title_label": "HTTP Status Codes",
        "ranges": [
            {
                "category": "Informational",
                "range": "100–199",
                "description": "Request received, continuing process",
                "color": "blue",
                "icon": "ℹ️"
            },
            {
                "category": "Successful",
                "range": "200–299",
                "description": "Request was successfully received",
                "color": "green",
                "icon": "✓"
            }
        ]
    }
    '''
    data = slide.get('content', {})
    title_label = data.get('title_label', '')
    ranges = data.get('ranges', [])

    # Color palette
    color_map = {
        'blue':   ('52, 152, 219',  '41, 128, 185'),
        'green':  ('46, 204, 113',  '39, 174, 96'),
        'orange': ('230, 126, 34',  '211, 84, 0'),
        'red':    ('231, 76, 60',   '192, 57, 43'),
        'purple': ('155, 89, 182',  '142, 68, 173'),
        'yellow': ('241, 196, 15',  '243, 156, 18'),
        'teal':   ('26, 188, 156',  '22, 160, 133'),
        'pink':   ('232, 67, 147',  '214, 48, 128'),
        'gray':   ('149, 165, 166', '127, 140, 141'),
        'navy':   ('44, 62, 80',    '33, 47, 60'),
    }

    # Default color sequence if user doesn't specify
    default_sequence = ['blue', 'green', 'orange', 'red', 'purple', 'teal', 'yellow', 'pink', 'gray', 'navy']

    content = []

    # Define colors for each range
    for i, rng in enumerate(ranges):
        user_color = rng.get('color', default_sequence[i % len(default_sequence)])
        colors = color_map.get(user_color, color_map['blue'])
        content.append(f'\\definecolor{{rng_bg{i}}}{{RGB}}{{{colors[0]}}}')
        content.append(f'\\definecolor{{rng_dark{i}}}{{RGB}}{{{colors[1]}}}')

    # Optional header label
    if title_label:
        content.append('\\begin{center}')
        content.append(
            '{\\sffamily\\large\\textbf{' + latex_escape_text(title_label) + '}}'
        )
        content.append('\\end{center}')
        content.append('\\vspace{0.2cm}')

    # Build the stacked range chart using TikZ
    content.append('\\begin{center}')
    content.append('\\begin{tikzpicture}[')
    content.append('    every node/.style={font=\\sffamily},')
    content.append('    row/.style={')
    content.append('        minimum height=1cm,')
    content.append('        text depth=0pt,')
    content.append('        inner sep=6pt')
    content.append('    }')
    content.append(']')

    row_height = 1.2
    total_rows = len(ranges)

    for i, rng in enumerate(ranges):
        category = latex_escape_text(rng.get('category', ''))
        range_val = latex_escape_text(rng.get('range', ''))
        description = latex_escape_text(rng.get('description', ''))
        icon = rng.get('icon', '')

        y = (total_rows - 1 - i) * row_height

        # Range badge (left column)
        content.append(
            f'  \\node[row, fill=rng_bg{i}, text=white, rounded corners=4pt, '
            f'minimum width=2.8cm, anchor=east] at (0, {y}) '
            f'{{\\textbf{{\\large {range_val}}}}};'
        )

        # Category name (middle column)
        icon_text = f'{icon} ' if icon else ''
        content.append(
            f'  \\node[row, fill=rng_bg{i}!15, text=rng_dark{i}, rounded corners=4pt, '
            f'minimum width=3.5cm, anchor=west] at (0.15, {y}) '
            f'{{\\textbf{{{icon_text}{category}}}}};'
        )

        # Description (right column)
        if description:
            content.append(
                f'  \\node[row, anchor=west, text width=5.5cm, align=left, '
                f'text=gray!80] at (3.85, {y}) '
                f'{{\\small {description}}};'
            )

        # Connector line
        content.append(
            f'  \\draw[rng_bg{i}, thick] (3.7, {y}) -- (3.8, {y});'
        )

    content.append('\\end{tikzpicture}')
    content.append('\\end{center}')

    return content
