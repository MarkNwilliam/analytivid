'''
Scene: Data Chart
- adjustbox overflow protection
- Adaptive font sizing
- Insight truncation
- Auto-resolves URLs, converts formats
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

def generate_data_chart(slide=None):
    data = slide.get('content', {})
    raw_image = data.get('chart_image') or data.get('image') or data.get('path', '')
    title = data.get('chart_title') or data.get('title', 'Data Chart')
    insights = data.get('insights') or data.get('notes', [])

    chart_image = _resolve(raw_image, data.get('image_keyword', ''))

    num_insights = len(insights)
    if num_insights > 6:
        insight_font, max_insight = '\\scriptsize', 50
    elif num_insights > 4:
        insight_font, max_insight = '\\footnotesize', 60
    else:
        insight_font, max_insight = '\\small', 80

    content = []
    content.append('\\begin{center}')
    content.append('\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.85\\textheight, keepaspectratio}')
    content.append(f'{{\\Large\\textbf{{{escape_latex(title)[:60]}}}}}')
    content.append('\\vspace{0.2cm}')

    if chart_image:
        safe_path = chart_image.replace('\\', '/')
        content.append(
            f'\\includegraphics[width=0.85\\textwidth, height=0.55\\textheight, keepaspectratio]{{{safe_path}}}'
        )

    content.append('\\vspace{0.2cm}')

    if insights:
        content.append(f'\\begin{{itemize}}[leftmargin=*, itemsep=1pt]')
        for insight in insights:
            safe = escape_latex(str(insight))[:max_insight]
            content.append(f'\\item {{{insight_font} {safe}}}')
        content.append('\\end{itemize}')

    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
