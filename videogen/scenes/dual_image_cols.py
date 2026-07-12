# Source Generated with Decompyle++
# File: dual_image_cols.cpython-312.pyc (Python 3.12)

'''
Scene 42: Dual Image Columns
Two images side-by-side in their own columns.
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

def generate_dual_image_cols(slide=None):
    data = slide.get('content', {})
    raw1 = data.get('image1') or data.get('left_image', '')
    raw2 = data.get('image2') or data.get('right_image', '')
    kw1 = data.get('image_keyword1') or data.get('left_keyword', '')
    kw2 = data.get('image_keyword2') or data.get('right_keyword', '')
    image1 = _resolve(raw1, kw1)
    image2 = _resolve(raw2, kw2)
    content = [
        '\\vfill']
    content.append('\\begin{columns}[T]')
    content.append('  \\column{0.48\\textwidth}')
    content.append('  \\begin{center}')
    if image1:
        safe_path1 = image1.replace('\\', '/')
        content.append('    \\begin{adjustbox}{max width=\\linewidth, max height=0.75\\textheight, keepaspectratio}')
        content.append(f'''      \\includegraphics{{{safe_path1}}}''')
        content.append('    \\end{adjustbox}')
    else:
        kw1 = data.get('image_keyword1', 'Image 1')
        content.append('    \\textcolor{gray}{\\textit{[ ' + kw1 + ' ]}}')
    content.append('  \\end{center}')
    content.append('  \\column{0.48\\textwidth}')
    content.append('  \\begin{center}')
    if image2:
        safe_path2 = image2.replace('\\', '/')
        content.append('    \\begin{adjustbox}{max width=\\linewidth, max height=0.75\\textheight, keepaspectratio}')
        content.append(f'''      \\includegraphics{{{safe_path2}}}''')
        content.append('    \\end{adjustbox}')
    else:
        kw2 = data.get('image_keyword2', 'Image 2')
        content.append('    \\textcolor{gray}{\\textit{[ ' + kw2 + ' ]}}')
    content.append('  \\end{center}')
    content.append('\\end{columns}')
    content.append('\\vfill')
    return content

