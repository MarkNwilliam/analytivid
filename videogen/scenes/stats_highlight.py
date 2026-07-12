'''
Scene: Stats Highlight
- Big number callouts with labels
- 1-4 stats in a tcolorbox row
- Adaptive font sizing
- AI predictive keys: stats, numbers, highlights, metrics
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_stats_highlight(slide=None):
    data = slide.get('content', {})
    title = data.get('title') or data.get('heading', '')
    stats = data.get('stats') or data.get('numbers') or data.get('highlights') or data.get('metrics', [])

    if not stats:
        stats = [{'number': '0', 'label': 'No data'}]

    num_stats = len(stats[:4])
    total_len = sum(len(str(s.get('number', ''))) + len(str(s.get('label', ''))) for s in stats)

    if num_stats > 3 or total_len > 200:
        num_font, label_font = '\\Huge', '\\scriptsize'
    elif num_stats > 2 or total_len > 120:
        num_font, label_font = '\\Huge', '\\footnotesize'
    else:
        num_font, label_font = '\\Huge', '\\small'

    colors = [
        ('52, 152, 219', '41, 128, 185'),
        ('46, 204, 113', '39, 174, 96'),
        ('155, 89, 182', '142, 68, 173'),
        ('241, 196, 15', '243, 156, 18'),
    ]

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    if title:
        content.append(f'{{\\sffamily\\Large\\textbf{{{_escape(title)[:50]}}}}}')
        content.append('\\vspace{0.4cm}')

    for i, stat in enumerate(stats[:4]):
        rgb_main, rgb_dark = colors[i % len(colors)]
        content.append(f'\\definecolor{{stat{i}}}{{RGB}}{{{rgb_main}}}')
        content.append(f'\\definecolor{{stat{i}_d}}{{RGB}}{{{rgb_dark}}}')

    content.append('\\begin{tikzpicture}')
    for i, stat in enumerate(stats[:4]):
        number = _escape(str(stat.get('number') or stat.get('value', '')))[:15]
        label = _escape(str(stat.get('label') or stat.get('name') or stat.get('description', '')))[:30]
        prefix = _escape(str(stat.get('prefix', '')))[:5]
        suffix = _escape(str(stat.get('suffix', '')))[:5]

        x = i * (9.0 / num_stats)
        w = 8.5 / num_stats

        content.append(
            f'\\node[draw=stat{i}!60, fill=stat{i}!5, rounded corners=6pt, '
            f'text width={w}cm, align=center, inner sep=8pt] at ({x + w/2}, 0) {{'
            f'{{\\sffamily {num_font}\\textcolor{{stat{i}}}{{\\textbf{{{prefix}{number}{suffix}}}}}}} '
            f'\\\\[4pt] '
            f'{{\\sffamily {label_font}\\textcolor{{stat{i}_d}}{{{label}}}}} }};'
        )
    content.append('\\end{tikzpicture}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
