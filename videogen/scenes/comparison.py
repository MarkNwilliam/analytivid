'''
Scene: Comparison Table
- adjustbox overflow protection
- Adaptive font sizing by row/column count
- Cell text truncation to prevent overflows
- Predictive key support for AI agents
'''
from typing import Dict, List

def _escape(text):
    if text is None: return ''
    text = str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_comparison(slide=None):
    data = slide.get('content', {})

    headers = data.get('headers') or data.get('columns') or data.get('titles', [])
    rows = data.get('rows') or data.get('data') or data.get('values', [])
    alignment = data.get('alignment', 'l' * max(len(headers), 1))

    num_cols = max(len(headers), 1)
    num_rows = len(rows)

    from .design_system import pick_font, wrap_text_bullets
    # ── Adaptive sizing (scale font before truncating) ─────────────
    total_text = sum(len(str(h)) for h in headers) + sum(
        len(str(c)) for row in rows for c in (row if isinstance(row, list) else row.values() if isinstance(row, dict) else [row])
    )
    font_size, max_cell_len = pick_font(total_text, num_rows + num_cols, base_idx=6)
    # Cap cell length for table readability
    max_cell_len = min(max_cell_len, 40)

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append(f'{font_size}')
    content.append(f'\\begin{{tabular}}{{{alignment}}}')
    content.append('\\toprule')

    if headers:
        safe_headers = []
        for h in headers:
            h_str = _escape(h)
            if len(h_str) > max_cell_len:
                h_lines = wrap_text_bullets(h_str, max_line_len=max_cell_len)
                h_str = ' '.join(h_lines)[:max_cell_len]
            safe_headers.append(h_str)
        content.append(' & '.join(safe_headers) + ' \\\\')
        content.append('\\midrule')

    for row in rows:
        if isinstance(row, list):
            cells = []
            for c in row:
                c_str = _escape(c)
                if len(c_str) > max_cell_len:
                    c_lines = wrap_text_bullets(c_str, max_line_len=max_cell_len)
                    c_str = ' '.join(c_lines)[:max_cell_len]
                cells.append(c_str)
        elif isinstance(row, dict):
            cells = []
            for h in headers:
                c_str = _escape(row.get(h, ''))
                if len(c_str) > max_cell_len:
                    c_lines = wrap_text_bullets(c_str, max_line_len=max_cell_len)
                    c_str = ' '.join(c_lines)[:max_cell_len]
                cells.append(c_str)
        else:
            cells = [_escape(str(row))]
        content.append(' & '.join(cells) + ' \\\\')

    content.append('\\bottomrule')
    content.append('\\end{tabular}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')

    return content
