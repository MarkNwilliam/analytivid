'''
Central Design System for Educational Diagrams — v2 (Multi-Theme Support)
- Curated color palettes for various educational moods
- Random or deterministic theme selection per scene
- Unified TikZ styling
'''
import random

# ── Theme Library (Curated Premium Palettes) ──────────────────────────
THEMES = {
    'Ocean': {
        'primary': '3b82f6', 'secondary': '10b981', 'accent': 'f43f5e',
        'cycle': ['3b82f6', '6366f1', '14b8a6', '0ea5e9', '10b981']
    },
    'Sunset': {
        'primary': 'f59e0b', 'secondary': 'ef4444', 'accent': '6366f1',
        'cycle': ['f59e0b', 'f97316', 'ef4444', 'ec4899', '8b5cf6']
    },
    'Forest': {
        'primary': '10b981', 'secondary': '84cc16', 'accent': 'f59e0b',
        'cycle': ['059669', '10b981', '84cc16', 'a8a29e', 'f59e0b']
    },
    'Neon': {
        'primary': '8b5cf6', 'secondary': 'ec4899', 'accent': '06b6d4',
        'cycle': ['8b5cf6', 'd946ef', 'ec4899', '06b6d4', '14b8a6']
    },
    'Slate': {
        'primary': '475569', 'secondary': '64748b', 'accent': '3b82f6',
        'cycle': ['334155', '475569', '64748b', '94a3b8', 'cbd5e1']
    },
    'Royal': {
        'primary': '4338ca', 'secondary': '7c3aed', 'accent': 'facc15',
        'cycle': ['4338ca', '4f46e5', '7c3aed', '9333ea', 'facc15']
    }
}

# Default theme for initialization
_CURRENT_THEME = THEMES['Ocean']

def set_theme(name):
    '''Set the active theme globally for current generation.'''
    global _CURRENT_THEME
    if name in THEMES:
        _CURRENT_THEME = THEMES[name]

def set_theme_by_index(index):
    '''Deterministically pick a theme based on index.'''
    global _CURRENT_THEME
    names = list(THEMES.keys())
    _CURRENT_THEME = THEMES[names[index % len(names)]]

# ── TikZ Color Definitions ──────────────────────────────────────────
def get_tikz_color_defs(index=None):
    r'''Returns a list of LaTeX \definecolor commands. If index is given, prefixes names with scene_{index}_.'''
    if index is not None:
        names = list(THEMES.keys())
        theme = THEMES[names[index % len(names)]]
        prefix = f'scene{index}'
    else:
        theme = _CURRENT_THEME
        prefix = ''

    cmds = []
    # Primary/Secondary/Accent
    for key in ['primary', 'secondary', 'accent']:
        hex_code = theme[key]
        r, g, b = int(hex_code[0:2], 16), int(hex_code[2:4], 16), int(hex_code[4:6], 16)
        name = f'{prefix}{key}' if prefix else key
        cmds.append(f'\\definecolor{{{name}}}{{RGB}}{{{r}, {g}, {b}}}')
    
    # Cycle colors
    for i, hex_code in enumerate(theme['cycle']):
        r, g, b = int(hex_code[0:2], 16), int(hex_code[2:4], 16), int(hex_code[4:6], 16)
        name = f'{prefix}theme_{i}' if prefix else f'theme_{i}'
        cmds.append(f'\\definecolor{{{name}}}{{RGB}}{{{r}, {g}, {b}}}')
    
    return cmds

# ── Dynamic Palette Cycle ──────────────────────────────────────────
def get_color_at(index):
    '''Returns a color name from the current theme cycle.'''
    n = len(_CURRENT_THEME['cycle'])
    return f'theme_{index % n}'

def get_tint_at(index, weight=15):
    '''Returns a tinted version of a theme color.'''
    color = get_color_at(index)
    return f'{color}!{weight}'

# ── Font Scaling Helpers ─────────────────────────────────────────────
# Instead of truncating text, scale font down first. Only truncate as last resort.

FONT_SIZES = ['\\Huge', '\\huge', '\\LARGE', '\\Large', '\\large',
              '\\normalsize', '\\small', '\\footnotesize', '\\scriptsize', '\\tiny']

def pick_font(text_len, item_count=1, base_idx=5):
    '''
    Pick the best font size based on text length and item count.
    base_idx=5 means start at \\normalsize. Returns (font_cmd, max_chars).
    max_chars is the truncation limit at this font size.
    '''
    # Estimate density: more items or longer text → smaller font
    density = text_len + item_count * 15
    if density > 600:
        idx = 9  # \\tiny
    elif density > 450:
        idx = 8  # \\scriptsize
    elif density > 300:
        idx = 7  # \\footnotesize
    elif density > 200:
        idx = 6  # \\small
    elif density > 120:
        idx = 5  # \\normalsize
    elif density > 60:
        idx = 4  # \\large
    else:
        idx = 3  # \\Large
    idx = max(3, min(idx, 9))  # clamp between \\Large and \\tiny
    font_cmd = FONT_SIZES[idx]
    # Max chars before truncation at this font: smaller font = more chars allowed
    max_chars = 200 - (idx - 3) * 15  # ranges from 200 (Large) to 95 (tiny)
    return font_cmd, max_chars

def smart_text(text, font_cmd, max_chars):
    '''
    Return escaped text, scaled to font_cmd. Only truncate if exceeding max_chars.
    Always returns (escaped_text, font_cmd_used).
    '''
    from . import design_system as _ds
    # Escape text
    if not isinstance(text, str): text = str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    if len(text) > max_chars:
        text = text[:max_chars - 3] + '...'
    return text


def wrap_text(text, max_line_len=55):
    '''
    Split long text into lines at natural break points.
    Returns a list of lines. Each line is <= max_line_len chars.
    Breaks at: sentence endings (.!?), commas, semicolons, dashes, pipes, colons, " and ", " which ".
    Falls back to hard break at max_line_len if no natural break found.
    '''
    if not isinstance(text, str):
        text = str(text)
    text = text.strip()
    if len(text) <= max_line_len:
        return [text]

    lines = []
    current = ''

    import re
    # Split on sentence endings followed by space
    sentences = re.split(r'(?<=[.!?])\s+', text)

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        # If this sentence alone fits, add it
        if len(sentence) <= max_line_len:
            if current:
                candidate = current + ' ' + sentence
                if len(candidate) <= max_line_len:
                    current = candidate
                    continue
                else:
                    lines.append(current)
                    current = sentence
                    continue
            else:
                current = sentence
                continue

        # Sentence is too long — break at commas/semicolons/colons/pipes
        parts = re.split(r'(?<=[,;:|])\s*', sentence)
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if not current:
                if len(part) > max_line_len:
                    # Hard break the part immediately
                    while len(part) > max_line_len:
                        break_at = part.rfind(' ', 0, max_line_len)
                        if break_at < max_line_len // 2:
                            break_at = max_line_len
                        lines.append(part[:break_at].strip())
                        part = part[break_at:].strip()
                    current = part
                else:
                    current = part
            elif len(current) + 1 + len(part) <= max_line_len:
                current = current + ' ' + part
            else:
                if current:
                    lines.append(current)
                # If single part is still too long, hard break it
                if len(part) > max_line_len:
                    while len(part) > max_line_len:
                        break_at = part.rfind(' ', 0, max_line_len)
                        if break_at < max_line_len // 2:
                            break_at = max_line_len
                        lines.append(part[:break_at].strip())
                        part = part[break_at:].strip()
                    current = part
                else:
                    current = part

    if current:
        lines.append(current)

    return lines if lines else [text[:max_line_len]]


def wrap_text_latex(text, max_line_len=55):
    '''
    Returns text with LaTeX line breaks (\\\\) inserted at natural break points.
    Use in LaTeX content where you need manual line wrapping.
    '''
    lines = wrap_text(text, max_line_len)
    return ' \\\\\\ '.join(lines)


# ── Context-Aware Wrapping ──────────────────────────────────────────
# Different contexts need different line lengths for best readability.

def wrap_text_bullets(text, max_line_len=45):
    '''Wrap text for bullet points — tighter lines for readability in lists.'''
    return wrap_text(text, max_line_len)

def wrap_text_paragraph(text, max_line_len=65):
    '''Wrap text for paragraphs — wider lines for flowing prose.'''
    return wrap_text(text, max_line_len)

def wrap_text_title(text, max_line_len=40):
    '''Wrap text for titles/headings — very short lines for impact.'''
    return wrap_text(text, max_line_len)

def wrap_text_callout(text, max_line_len=55):
    '''Wrap text for callout boxes — moderate width for emphasis.'''
    return wrap_text(text, max_line_len)

def wrap_text_label(text, max_line_len=25):
    '''Wrap text for TikZ node labels — very short for diagrams.'''
    return wrap_text(text, max_line_len)


# ── Safe Spacing Constants ──────────────────────────────────────────
# Consistent vertical spacing to prevent overlapping elements.

SPACING = {
    'xs':    '\\vspace{0.05cm}',
    'small': '\\vspace{0.1cm}',
    'med':   '\\vspace{0.2cm}',
    'large': '\\vspace{0.4cm}',
    'xlarge':'\\vspace{0.6cm}',
}

# ── Overflow Protection Helpers ──────────────────────────────────────
# Wrapping content in adjustbox with sensible defaults.

def overflow_protect(content_lines, max_width='0.95\\textwidth', max_height='0.85\\textheight'):
    '''
    Wraps a list of LaTeX content lines in an adjustbox for overflow protection.
    Returns the wrapped lines.
    '''
    result = []
    result.append('\\begin{center}')
    result.append(f'\\begin{{adjustbox}}{{max width={max_width}, max height={max_height}, keepaspectratio}}')
    result.extend(content_lines)
    result.append('\\end{adjustbox}')
    result.append('\\end{center}')
    return result

def get_shared_tikz_styles():
    '''Returns common TikZ styles using current theme colors.'''
    return [
        '  \\tikzset{',
        '    premium_box/.style={rectangle, rounded corners=6pt, draw=primary!60, fill=primary!5, inner sep=6pt, font=\\sffamily, align=center},',
        '    premium_shadow/.style={drop shadow={shadow xshift=2pt, shadow yshift=-2pt, opacity=0.2}},',
        '    premium_line/.style={thick, primary!70, -{Stealth[scale=1.2]}},',
        '    premium_dot/.style={circle, fill=primary, inner sep=2pt},',
        '  }'
    ]
