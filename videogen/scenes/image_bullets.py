#!/usr/bin/env python3
'''
Scene 40: Image Bullets
Two-column layout with bullet points on one side and an image on the other.
Supports flexible image positioning via the 'image_side' parameter.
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

def generate_image_bullets(slide: Dict[str, Any] = None) -> List[str]:
    '''Generate Image Bullets scene.'''
    if not slide:
        return []
        
    data = slide.get('content', {})
    bullets = data.get('bullets') or data.get('items') or data.get('points', [])
    raw_image = data.get('image') or data.get('image_path') or data.get('img', '')
    image_side = data.get('image_side', 'right')

    # Resolve image (URL → local, convert format, or search by keyword)
    image_path = _resolve(raw_image, data.get('image_keyword', ''))
    
    content = []
    content.append('\\begin{columns}[T]')
    
    def add_bullets_column():
        content.append('  \\column{0.5\\textwidth}')
        if bullets:
            content.append('  \\begin{itemize}')
            for item in bullets:
                # Basic LaTeX escaping
                safe_item = str(item).replace('&', '\\&').replace('%', '\\%').replace('#', '\\#').replace('$', '\\$').replace('_', '\\_')
                content.append(f'    \\item {safe_item}')
            content.append('  \\end{itemize}')
            
    def add_image_column():
        content.append('  \\column{0.45\\textwidth}')
        content.append('  \\begin{center}')
        if image_path:
            # Use forward slashes for LaTeX compatibility
            safe_path = image_path.replace('\\', '/')
            # adjustbox helps ensure the image fits within the slide
            content.append('    \\begin{adjustbox}{max width=\\linewidth, max height=0.7\\textheight, keepaspectratio}')
            content.append(f'      \\includegraphics{{{safe_path}}}')
            content.append('    \\end{adjustbox}')
        else:
            image_keyword = data.get('image_keyword', 'Unspecified Keyword')
            content.append(f'    \\textcolor{{gray}}{{\\textit{{[Image: {image_keyword}]}}}}')
        content.append('  \\end{center}')

    if image_side == 'left':
        add_image_column()
        add_bullets_column()
    else:
        add_bullets_column()
        add_image_column()
        
    content.append('\\end{columns}')
    return content

if __name__ == "__main__":
    # Test case
    test_slide = {
        "title": "Machine Learning Benefits",
        "content": {
            "bullets": [
                "Automated pattern recognition",
                "High-speed data processing",
                "Predictive analytics",
                "Continuous learning"
            ],
            "image_keyword": "neural network",
            "image_side": "left"
        }
    }
    print("\n".join(generate_image_bullets(test_slide)))
