'''
Scene: Labeled Diagram
- adjustbox overflow protection
- Label text truncation
- Auto-resolves URLs, converts formats, searches by keyword
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def _resolve(img_path, keyword=''):
    '''Resolve image path: handle URLs, convert formats, search by keyword.'''
    try:
        from .wiki_image_search import resolve_image, search_wiki_image
        if img_path:
            resolved = resolve_image(img_path)
            if resolved:
                return resolved
        if keyword:
            resolved = search_wiki_image(keyword)
            if resolved:
                return resolved
    except Exception:
        pass
    return img_path

def generate_labeled_diagram(slide=None):
    data = slide.get('content', {})
    raw_image = data.get('image') or data.get('image_path', '')
    labels = data.get('labels') or data.get('callouts', [])
    image_path = _resolve(raw_image, data.get('image_keyword', ''))

    content = []
    if image_path:
        safe_path = image_path.replace('\\', '/')
        content.append('\\begin{center}')
        content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
        content.append('\\begin{tikzpicture}[remember picture]')
        content.append(
            f'  \\node[anchor=south west, inner sep=0] (image) at (0,0)'
            f' {{\\includegraphics[width=11cm, height=7.5cm, keepaspectratio]{{{safe_path}}}}};'
        )
        content.append('  \\begin{scope}[x={(image.south east)}, y={(image.north west)}]')
        for i, label in enumerate(labels):
            if isinstance(label, str):
                label = {
                    'text': label,
                    'x': round(0.15 + (i % 3) * 0.35, 2),
                    'y': round(0.75 - (i // 3) * 0.35, 2),
                    'anchor': 'center'
                }
            text = escape_latex(str(label.get('text') or label.get('label', '')))[:30]
            x = label.get('x', 0.5)
            y = label.get('y', 0.5)
            anchor = label.get('anchor', 'center')
            content.append(
                f'  \\draw[ultra thick, white, -stealth] ({x},{y}+0.08) -- ({x},{y});'
            )
            content.append(
                f'  \\node[anchor={anchor}, fill=white, fill opacity=0.85, text opacity=1, '
                f'rounded corners=3pt, inner sep=4pt, font=\\small\\sffamily\\bfseries] '
                f'at ({x},{y}+0.09) {{{text}}};'
            )
        content.append('  \\end{scope}')
        content.append('\\end{tikzpicture}')
        content.append('\\end{adjustbox}')
        content.append('\\end{center}')
    else:
        image_keyword = data.get('image_keyword') or data.get('keyword', 'Unspecified')
        content.append('\\begin{center}')
        content.append(f'\\textcolor{{gray}}{{\\textit{{[Labeled Diagram Placeholder: {escape_latex(image_keyword)}]}}}}')
        content.append('\\end{center}')
    return content
