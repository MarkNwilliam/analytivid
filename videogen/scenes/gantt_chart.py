'''
Scene: Gantt Chart / Timeline
- Horizontal timeline with milestone bars
- 1-8 tasks with start/end percentages
- Adaptive font sizing
- AI predictive keys: tasks, milestones, timeline, schedule, phases
'''
from typing import Dict, List, Any

def _escape(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_gantt_chart(slide=None):
    data = slide.get('content', {})
    title = data.get('title') or data.get('heading', '')
    tasks = (data.get('tasks') or data.get('milestones') or data.get('timeline')
             or data.get('schedule') or data.get('phases') or data.get('items', []))

    if isinstance(tasks, list) and tasks and isinstance(tasks[0], str):
        n = len(tasks)
        tasks = [{'name': t, 'start': i * (100 // n), 'end': (i + 1) * (100 // n)} for i, t in enumerate(tasks)]

    num = len(tasks[:8])
    total_len = sum(len(str(t.get('name', ''))) for t in tasks)

    if num > 6 or total_len > 200:
        task_font = '\\scriptsize'
        max_name = 20
    elif num > 4 or total_len > 120:
        task_font = '\\footnotesize'
        max_name = 25
    else:
        task_font = '\\small'
        max_name = 30

    colors = [
        '52, 152, 219',   # blue
        '46, 204, 113',   # green
        '155, 89, 182',   # purple
        '241, 196, 15',   # yellow
        '231, 76, 60',    # red
        '26, 188, 156',   # teal
        '52, 73, 94',     # dark blue
        '230, 126, 34',   # orange
    ]

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    if title:
        content.append(f'{{\\sffamily\\Large\\textbf{{{_escape(title)[:50]}}}}}')
        content.append('\\vspace{0.3cm}')

    # Table-based Gantt
    content.append('\\begin{tikzpicture}')
    content.append('\\definecolor{gantt_row}{RGB}{245, 248, 250}')

    bar_height = 0.45
    row_spacing = 0.55
    label_width = 3.5
    chart_width = 8.5

    for i, task in enumerate(tasks[:8]):
        name = _escape(str(task.get('name') or task.get('task') or task.get('label', '')))[:max_name]
        start = float(task.get('start') or task.get('from') or 0)
        end = float(task.get('end') or task.get('to') or 100)
        if start >= end:
            end = min(start + 20, 100)

        rgb = colors[i % len(colors)]
        content.append(f'\\definecolor{{gantt_c{i}}}{{RGB}}{{{rgb}}}')

        y = -i * row_spacing

        # Row background
        if i % 2 == 0:
            content.append(
                f'\\fill[gantt_row!50] (-0.2, {y + bar_height/2}) rectangle '
                f'({label_width + chart_width + 0.2}, {y - bar_height/2});'
            )

        # Task name
        content.append(
            f'\\node[anchor=east, align=right, text width={label_width}cm, '
            f'font=\\sffamily\\small] at (0, {y}) {{{name}}};'
        )

        # Bar
        x_start = label_width + (start / 100) * chart_width
        bar_w = ((end - start) / 100) * chart_width
        content.append(
            f'\\fill[gantt_c{i}, rounded corners=2pt] '
            f'({x_start}, {y + bar_height/2}) rectangle ({x_start + bar_w}, {y - bar_height/2});'
        )

        # Percentage label on bar
        pct = int(end - start)
        content.append(
            f'\\node[font=\\sffamily\\tiny, text=white] at ({x_start + bar_w/2}, {y}) {{{pct}\\%}};'
        )

    # Bottom axis labels
    y_axis = -num * row_spacing - 0.2
    content.append(f'\\draw[gray!40, thin] ({label_width}, {y_axis + 0.3}) -- ({label_width + chart_width}, {y_axis + 0.3});')
    for pct in [0, 25, 50, 75, 100]:
        x = label_width + (pct / 100) * chart_width
        content.append(f'\\node[font=\\sffamily\\tiny, text=gray] at ({x}, {y_axis}) {{{pct}\\%}};')

    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
