r'''
Scene: Chemistry Explainer — v1 Hardened
- Uses mhchem for formulas and equations (\ce)
- Uses chemfig for structural diagrams (\chemfig)
- Premium layout with central visual and side property box
- Adaptive font sizes for long equations
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    replacements = [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                    ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                    ('}','\\}'),('~','\\textasciitilde{}')]
    for char, rep in replacements:
        text = text.replace(char, rep)
    return text

def generate_chemistry_explainer(slide=None):
    '''Generate a professional chemistry explainer scene.'''
    data        = slide.get('content', {})
    formula     = data.get('formula', '')      # e.g. "H2O"
    structure   = data.get('structure', '')    # e.g. "O(-[1]H)(-[7]H)" for chemfig
    equation    = data.get('equation', '')     # e.g. "2H2 + O2 -> 2H2O"
    description = escape_latex(data.get('description', ''))
    properties  = data.get('properties', [])   # list of {"key": "...", "value": "..."}

    content = []
    content.append('\\begin{center}')
    
    # ── Main Visual Area ──────────────────────────────────────────
    # We use a tcolorbox to frame the molecule or equation
    content.append('\\begin{tcolorbox}[colframe=primary!50, colback=white, boxrule=1pt, rounded corners, top=10pt, bottom=10pt]')
    content.append('  \\centering')
    
    if structure:
        # chemfig structure takes priority for molecules
        content.append(f'  \\chemfig{{{structure}}}')
        if formula:
            content.append(f'\\\\[10pt] \\ce{{{formula}}}')
    elif equation:
        # For chemical reactions
        # Scale equation if it's too long
        eq_size = '\\Large' if len(equation) < 30 else '\\normalsize'
        content.append(f'  {{{eq_size} \\ce{{{equation}}}}}')
    elif formula:
        # Simple formula fallback
        content.append(f'  {{\\Huge \\ce{{{formula}}}}}')
    
    content.append('\\end{tcolorbox}')
    
    # ── Description and Properties ────────────────────────────────
    if description or properties:
        content.append('\\vspace{0.4cm}')
        if properties:
            # Layout: Left column for description, Right column for properties
            content.append('\\begin{columns}[T]')
            content.append('  \\begin{column}{0.65\\textwidth}')
            if description:
                content.append(f'    \\small\\sffamily {description}')
            content.append('  \\end{column}')
            
            content.append('  \\begin{column}{0.3\\textwidth}')
            content.append('    \\begin{tcolorbox}[colframe=gray!20, colback=gray!5, boxrule=0.5pt, title=\\scriptsize Properties, fonttitle=\\bfseries\\sffamily]')
            content.append('      \\scriptsize\\sffamily')
            for prop in properties:
                k = escape_latex(prop.get('key', ''))
                v = escape_latex(prop.get('value', ''))
                content.append(f'      \\textbf{{{k}}}: {v}\\\\')
            content.append('    \\end{tcolorbox}')
            content.append('  \\end{column}')
            content.append('\\end{columns}')
        else:
            # Just description
            content.append(f'\\begin{{minipage}}{{0.8\\textwidth}}\\centering\\small\\sffamily {description}\\end{{minipage}}')

    content.append('\\end{center}')
    return content
