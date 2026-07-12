'''
Scene: Image Explainer
- adjustbox overflow protection
- Adaptive column widths
- Text escaping
- Point truncation
- Predictive key support
'''
from typing import Dict, List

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

def generate_image_explainer(slide=None):
    data = slide.get('content', {})
    raw_image = data.get('image') or data.get('image_path') or data.get('img', '')
    explanation = data.get('explanation') or data.get('text') or data.get('description', '')
    points = data.get('points') or data.get('items', [])

    image_path = _resolve(raw_image, data.get('image_keyword', ''))

    num_points = len(points)
    if num_points > 6:
        point_font = '\\scriptsize'
        max_point_len = 40
    elif num_points > 4:
        point_font = '\\footnotesize'
        max_point_len = 50
    else:
        point_font = '\\small'
        max_point_len = 60

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{columns}[T]')
    content.append('\\column{0.48\\textwidth}')
    content.append('\\begin{center}')
    if image_path:
        safe_path = image_path.replace('\\', '/')
        content.append(f'\\includegraphics[width=\\linewidth, height=0.7\\textheight, keepaspectratio]{{{safe_path}}}')
    else:
        content.append('\\textit{\\small No image provided}')
    content.append('\\end{center}')

    content.append('\\column{0.48\\textwidth}')
    if explanation:
        safe_exp = escape_latex(explanation)[:200]
        content.append(f'{{\\small {safe_exp}}}')

    if points:
        content.append('\\vspace{0.2cm}')
        content.append(f'\\begin{{itemize}}[leftmargin=*, itemsep=1pt]')
        for point in points:
            safe_pt = escape_latex(str(point))[:max_point_len]
            content.append(f'\\item {{{point_font} {safe_pt}}}')
        content.append('\\end{itemize}')

    content.append('\\end{columns}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
