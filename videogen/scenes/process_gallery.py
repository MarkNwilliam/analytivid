'''
Scene: Process Gallery (2x2 Grid)
- adjustbox overflow protection
- Caption truncation
- Auto-resolves URLs, converts formats, searches by keyword
'''
from typing import Dict, List, Any

def _escape(text):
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

def generate_process_gallery(slide=None):
    data = slide.get('content', {})

    # ── Support both fixed keys and list-based AI format ───────────
    images = []
    captions = []
    if data.get('items') and isinstance(data['items'], list):
        for item in data['items'][:4]:
            raw_img = item.get('image') or item.get('path', '')
            images.append(_resolve(raw_img, item.get('image_keyword', '')))
            captions.append(item.get('caption') or item.get('text', ''))
    else:
        for i in range(1, 5):
            raw_img = data.get(f'image{i}') or data.get(f'image_keyword{i}', '')
            images.append(_resolve(raw_img, data.get(f'image_keyword{i}', '')))
            captions.append(data.get(f'caption{i}', ''))

    max_cap_len = 40

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append('\\begin{tabular}{cc}')

    # Row 1
    row1 = []
    for i in range(2):
        img = images[i] if i < len(images) else ''
        cap = _escape(captions[i] if i < len(captions) else '')[:max_cap_len]
        if img:
            safe_path = img.replace('\\', '/')
            row1.append(
                f'\\begin{{minipage}}{{0.42\\textwidth}}'
                f'\\centering '
                f'\\includegraphics[width=0.8\\linewidth, height=3cm, keepaspectratio]{{{safe_path}}} \\\\'
                f'\\scriptsize {cap} '
                f'\\end{{minipage}}'
            )
        else:
            row1.append('\\begin{minipage}{0.42\\textwidth} \\centering \\scriptsize [No Image] \\end{minipage}')

    content.append(' & '.join(row1) + ' \\\\ [0.8cm]')

    # Row 2
    row2 = []
    for i in range(2, 4):
        img = images[i] if i < len(images) else ''
        cap = _escape(captions[i] if i < len(captions) else '')[:max_cap_len]
        if img:
            safe_path = img.replace('\\', '/')
            row2.append(
                f'\\begin{{minipage}}{{0.42\\textwidth}}'
                f'\\centering '
                f'\\includegraphics[width=0.8\\linewidth, height=3cm, keepaspectratio]{{{safe_path}}} \\\\'
                f'\\scriptsize {cap} '
                f'\\end{{minipage}}'
            )
        else:
            row2.append('\\begin{minipage}{0.42\\textwidth} \\centering \\scriptsize [No Image] \\end{minipage}')

    content.append(' & '.join(row2) + ' \\\\')
    content.append('\\end{tabular}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
