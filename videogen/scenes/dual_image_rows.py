# Source Generated with Decompyle++
# File: dual_image_rows.cpython-312.pyc (Python 3.12)

'''
Scene 41: Dual Image Rows
Two blocks of text and image, each on its own row.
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

def generate_dual_image_rows(slide=None):
    data = slide.get('content', {})
    text1 = data.get('text1') or data.get('title1', '')
    raw1 = data.get('image1') or data.get('left_image', '')
    text2 = data.get('text2') or data.get('title2', '')
    raw2 = data.get('image2') or data.get('right_image', '')
    image1 = _resolve(raw1, data.get('image_keyword1', ''))
    image2 = _resolve(raw2, data.get('image_keyword2', ''))
    content = [
        '\\begin{center}']
    if text1:
        content.append('\\begin{adjustbox}{max width=0.9\\textwidth, max height=0.12\\textheight}')
        content.append('  \\begin{minipage}{1.1\\textwidth}')
        content.append('    \\centering')
        safe_text1 = text1.replace('&', '\\&').replace('%', '\\%').replace('#', '\\#')
        content.append(f'''    {{\\large {safe_text1}}}''')
        content.append('  \\end{minipage}')
        content.append('\\end{adjustbox}')
        content.append('\\vspace{0.15cm}')
    if image1:
        safe_path1 = image1.replace('\\', '/')
        content.append('\\begin{adjustbox}{max width=0.85\\textwidth, max height=0.28\\textheight, keepaspectratio}')
        content.append(f'''  \\includegraphics{{{safe_path1}}}''')
        content.append('\\end{adjustbox}')
        content.append('\\vspace{0.3cm}')
    if text2:
        content.append('\\begin{adjustbox}{max width=0.9\\textwidth, max height=0.12\\textheight}')
        content.append('  \\begin{minipage}{1.1\\textwidth}')
        content.append('    \\centering')
        safe_text2 = text2.replace('&', '\\&').replace('%', '\\%').replace('#', '\\#')
        content.append(f'''    {{\\large {safe_text2}}}''')
        content.append('  \\end{minipage}')
        content.append('\\end{adjustbox}')
        content.append('\\vspace{0.15cm}')
    if image2:
        safe_path2 = image2.replace('\\', '/')
        content.append('\\begin{adjustbox}{max width=0.85\\textwidth, max height=0.28\\textheight, keepaspectratio}')
        content.append(f'''  \\includegraphics{{{safe_path2}}}''')
        content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content

