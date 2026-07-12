'''
Scene: Content Layout
- adjustbox overflow protection for the whole slide
- Adaptive font sizes for paragraphs and bullet points
- Long text truncation in callouts and paragraphs
- Predictive key support for AI agents
'''
from typing import Dict, List


def latex_escape_text(text):
    if text is None:
        return ""
    text = str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}'),
                     ('^','\\textasciicircum{}'),
                     ('\U0001f4a1','\\ding{43} '), ('\u26a0\ufe0f','\\ding{169} '),
                     ('\u2705','\\ding{51} '), ('\u274c','\\ding{55} '),
                     ('\U0001f680','$\\uparrow$'), ('\U0001f4ca','$\\ast$')]:
        text = text.replace(ch, rep)
    return text


def generate_content_layout(slide=None):
    from .design_system import (wrap_text, wrap_text_paragraph, wrap_text_bullets,
                                 wrap_text_callout, SPACING)

    data = slide.get('content', {})
    blocks = data.get('blocks', [])

    # ── Fallback: auto-construct from shorthand fields ─────────────
    if not blocks:
        if data.get('paragraphs') or data.get('columns') or data.get('text') or data.get('items'):
            if data.get('text'):
                blocks.append({'type': 'paragraph', 'text': data['text']})
            if data.get('paragraphs'):
                for p in data['paragraphs']:
                    blocks.append({'type': 'paragraph', 'text': p})
            if data.get('columns'):
                blocks.append({'type': 'columns', 'items': data['columns']})
            if data.get('items') and not data.get('columns'):
                pts = data.get('items')
                if isinstance(pts, list):
                    blocks.append({'type': 'columns', 'items': [
                        {'subtitle': '', 'style': 'bullets', 'points': pts}
                    ]})

    # ── Use normalsize always — wrapping handles overflow ──────────
    base_font = '\\normalsize'

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')

    content.extend([
        '\\definecolor{cl_accent}{RGB}{52, 152, 219}',
        '\\definecolor{cl_subtitle}{RGB}{44, 62, 80}',
        '\\definecolor{cl_callout_bg}{RGB}{255, 248, 225}',
        '\\definecolor{cl_callout_border}{RGB}{241, 196, 15}',
        '\\definecolor{cl_tip_bg}{RGB}{232, 245, 233}',
        '\\definecolor{cl_tip_border}{RGB}{76, 175, 80}',
    ])

    for block in blocks:
        block_type = block.get('type', 'paragraph')

        if block_type == 'paragraph':
            text = block.get('text', '')
            if text:
                # Wrap long paragraphs using context-aware wrapping
                lines = wrap_text_paragraph(text, max_line_len=65)
                safe = latex_escape_text(' '.join(lines))
                bold = block.get('bold', False)
                if bold:
                    content.append(f'{{{base_font} {{\\sffamily\\textbf{{{safe}}}}}}}')
                else:
                    content.append(f'{{{base_font} {safe}}}')
                content.append(SPACING['med'])

        elif block_type == 'heading':
            text = block.get('text', '')
            if text:
                # Wrap long headings with context-aware wrapping
                if len(text) > 50:
                    lines = wrap_text_paragraph(text, max_line_len=50)
                    text = ' '.join(lines)
                content.append(
                    f'{{{base_font} {{\\sffamily\\textcolor{{cl_accent}}{{\\textbf{{{latex_escape_text(text)}}}}}}}}}'
                )
                content.append(SPACING['small'])

        elif block_type == 'columns':
            items = block.get('items', [])
            num_cols = max(len(items), 1)
            col_width = round(0.95 / num_cols, 2)

            content.append('\\begin{columns}[T]')
            for item in items:
                content.append(f'\\column{{{col_width}\\textwidth}}')

                subtitle = item.get('subtitle') or item.get('title', '')
                if subtitle:
                    if len(subtitle) > 40:
                        sub_lines = wrap_text(subtitle, max_line_len=40)
                        subtitle = ' '.join(sub_lines)
                    content.append(
                        '\\begin{tcolorbox}[colback=cl_accent!8, colframe=cl_accent!50, '
                        'arc=4pt, boxrule=1pt, left=4pt, right=4pt, top=2pt, bottom=2pt]'
                    )
                    content.append(
                        f'{{{base_font} {{\\sffamily\\textbf{{\\textcolor{{cl_subtitle}}{{{latex_escape_text(subtitle)}}}}}}}}}'
                    )
                    content.append('\\end{tcolorbox}')
                    content.append('\\vspace{0.1cm}')

                style = item.get('style', 'bullets')
                points = item.get('points') or item.get('items', [])
                text = item.get('text', '')

                max_point_len = 55 if num_cols > 2 else 70

                if style == 'bullets' and points:
                    content.append('\\begin{itemize}[leftmargin=*, itemsep=2pt, topsep=0pt]')
                    for point in points:
                        pt_str = str(point)
                        if len(pt_str) > max_point_len:
                            pt_lines = wrap_text_bullets(pt_str, max_line_len=max_point_len)
                            pt = ' '.join(pt_lines)
                        else:
                            pt = pt_str
                        content.append(f'\\item {{{base_font} {latex_escape_text(pt)}}}')
                    content.append('\\end{itemize}')

                elif style == 'numbered' and points:
                    content.append('\\begin{enumerate}[leftmargin=*, itemsep=2pt, topsep=0pt]')
                    for point in points:
                        pt_str = str(point)
                        if len(pt_str) > max_point_len:
                            pt_lines = wrap_text_bullets(pt_str, max_line_len=max_point_len)
                            pt = ' '.join(pt_lines)
                        else:
                            pt = pt_str
                        content.append(f'\\item {{{base_font} {latex_escape_text(pt)}}}')
                    content.append('\\end{enumerate}')

                elif style == 'paragraph' and text:
                    lines = wrap_text_paragraph(text, max_line_len=65)
                    text = ' '.join(lines)
                    content.append(f'{{{base_font} {latex_escape_text(text)}}}')

                elif points:
                    content.append('\\begin{itemize}[leftmargin=*, itemsep=2pt, topsep=0pt]')
                    for point in points:
                        pt_str = str(point)
                        if len(pt_str) > max_point_len:
                            pt_lines = wrap_text_bullets(pt_str, max_line_len=max_point_len)
                            pt = ' '.join(pt_lines)
                        else:
                            pt = pt_str
                        content.append(f'\\item {{{base_font} {latex_escape_text(pt)}}}')
                    content.append('\\end{itemize}')

                elif text:
                    lines = wrap_text_paragraph(text, max_line_len=65)
                    text = ' '.join(lines)
                    content.append(f'{{{base_font} {latex_escape_text(text)}}}')

            content.append('\\end{columns}')
            content.append(SPACING['med'])

        elif block_type == 'callout':
            text = block.get('text', '')
            callout_type = block.get('callout_type', 'tip')

            if callout_type == 'warning':
                bg, border = 'cl_callout_bg', 'cl_callout_border'
            else:
                bg, border = 'cl_tip_bg', 'cl_tip_border'

            if text:
                # Wrap callout text with context-aware wrapping
                lines = wrap_text_callout(text, max_line_len=55)
                text = ' '.join(lines)
                content.append(
                    f'\\begin{{tcolorbox}}[colback={bg}, colframe={border}, '
                    'arc=6pt, boxrule=1.5pt, left=6pt, right=6pt, top=4pt, bottom=4pt]'
                )
                content.append(f'{{{base_font} {{\\sffamily {latex_escape_text(text)}}}}}')
                content.append('\\end{tcolorbox}')
                content.append(SPACING['small'])

        elif block_type == 'divider':
            content.append(SPACING['small'])
            content.append('\\noindent\\rule{\\textwidth}{0.4pt}')
            content.append(SPACING['small'])

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
