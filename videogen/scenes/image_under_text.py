# Source Generated with Decompyle++
# File: image_under_text.cpython-312.pyc (Python 3.12)

'''
Scene 39: Image Under Text
Displays a title/paragraph at the top and a centered image underneath.
Auto-resolves URLs, converts non-PDF-safe formats, searches by keyword.
'''
from typing import Dict, List, Any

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

def generate_image_under_text(slide=None):
    data = slide.get('content', {})
    text = data.get('text') or data.get('description', '')
    raw_image = data.get('image') or data.get('image_path', '')
    image_path = _resolve(raw_image, data.get('image_keyword', ''))
    content = [
        '\\begin{center}']
    if text:
        content.append('\\begin{adjustbox}{max width=0.9\\textwidth, max height=0.25\\textheight}')
        content.append('  \\begin{minipage}{1.1\\textwidth}')
        content.append('    \\centering')
        safe_text = text.replace('&', '\\&').replace('%', '\\%').replace('#', '\\#')
        content.append(f'''    {{\\large {safe_text}}}''')
        content.append('  \\end{minipage}')
        content.append('\\end{adjustbox}')
        content.append('\\vspace{0.4cm}')
    if image_path:
        safe_path = image_path.replace('\\', '/')
        content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.55\\textheight, keepaspectratio}')
        content.append(f'''\\includegraphics{{{safe_path}}}''')
        content.append('\\end{adjustbox}')
    else:
        image_keyword = data.get('image_keyword', 'Unspecified')
        content.append('\\textcolor{gray}{\\textit{[Image Placeholder: ' + image_keyword + ']}}')
    content.append('\\end{center}')
    return content

