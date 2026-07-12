# Source Generated with Decompyle++
# File: chemistry_reaction.cpython-312.pyc (Python 3.12)

'''
Scene 9: Chemistry Reaction
Oxidation and reduction arrows on chemical equations using mhchem and TikZ
'''
from typing import Dict, List

def generate_chemistry_reaction(slide = None):
    '''Generate chemistry reaction scene with stable underset/overset labels.'''
    data = slide.get('content', { })
    reactions = data.get('reactions', [])
    content = []
    
    for reaction in reactions:
        eq = reaction.get('equation', '')
        # If the AI provided arrows, we'll try to convert them to underset/overset if possible
        # or just render the equation.
        if eq:
            content.append('\\[')
            content.append(f'    \\ce{{{eq}}}')
            content.append('\\]')
            
        # If there are descriptions or labels, add them below
        labels = reaction.get('labels', [])
        if labels:
            content.append('\\begin{center}\\small')
            for i, lbl in enumerate(labels):
                suffix = '\\\\' if i < len(labels) - 1 else ''
                content.append(f'  \\textbf{{{lbl.get("type", "Info")}}}: {lbl.get("text", "")}{suffix}')
            content.append('\\end{center}')
            
        content.append('\\vspace{0.5cm}')
    return content

