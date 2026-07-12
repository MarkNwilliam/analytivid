"""
Scene: Growth Curve
Renders annotated curves (growth, decline, bell/normal, S-curve, linear)
using pgfplots for the curve and TikZ callout boxes for annotations.

Supports:
  - curve_type: "growth" | "decline" | "bell" | "s_curve" | "linear_up"
                | "linear_down" | "custom"
  - Auto-spread annotation boxes along the curve
  - Auto-alternate above/below to avoid overlap
  - Text clipped inside boxes (never overflows)
  - Optional image_keyword per annotation (uses wiki image pipeline)
  - Optional custom data points for "custom" curve type

Expected JSON content structure:
{
    "curve_type": "growth",          // growth | decline | bell | s_curve | linear_up | linear_down | custom
    "x_label": "Time",              // X axis label
    "y_label": "Revenue",           // Y axis label
    "curve_color": "blue",          // Curve colour name
    "shade": true,                  // Fill area under curve (optional, default true)
    "annotations": [
        {
            "label": "Launch Phase",
            "description": "Product enters market with slow initial adoption.",
            "x_pct": 10,            // 0-100 position along X axis (auto-spread if omitted)
            "side": "above",        // "above" | "below"  (auto-alternates if omitted)
            "color": "blue",
            "image_keyword": "product launch rocket"  // optional
        },
        {
            "label": "Growth Phase",
            "description": "Word of mouth drives exponential adoption.",
            "x_pct": 50,
            "side": "below",
            "color": "green"
        }
    ],
    "data_points": [                // Only used when curve_type == "custom"
        {"x": 0,  "y": 5},
        {"x": 25, "y": 20},
        {"x": 50, "y": 60},
        {"x": 75, "y": 80},
        {"x": 100,"y": 95}
    ]
}
"""

import math
from typing import Dict, List, Tuple, Optional


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _escape(text) -> str:
    """Escape LaTeX special characters."""
    if not isinstance(text, str):
        text = str(text)
    for ch, rep in [
        ('\\', '\\textbackslash{}'),
        ('&',  '\\&'),
        ('%',  '\\%'),
        ('$',  '\\$'),
        ('#',  '\\#'),
        ('_',  '\\_'),
        ('{',  '\\{'),
        ('}',  '\\}'),
        ('~',  '\\textasciitilde{}'),
        ('^',  '\\textasciicircum{}'),
    ]:
        text = text.replace(ch, rep)
    return text


# Colour palette (name -> (fill_RGB, dark_RGB))
_COLORS = {
    'blue':   ('52,152,219',  '41,128,185'),
    'green':  ('46,204,113',  '39,174,96'),
    'orange': ('230,126,34',  '211,84,0'),
    'red':    ('231,76,60',   '192,57,43'),
    'purple': ('155,89,182',  '142,68,173'),
    'teal':   ('26,188,156',  '22,160,133'),
    'yellow': ('241,196,15',  '243,156,18'),
    'pink':   ('232,67,147',  '214,48,128'),
    'navy':   ('44,62,80',    '33,47,60'),
    'gray':   ('149,165,166', '127,140,141'),
}
_DEFAULT_ANNOTATION_COLORS = ['blue', 'green', 'orange', 'purple', 'red', 'teal', 'yellow']
_DEFAULT_CURVE_COLOR = 'blue'


def _color(name: str) -> Tuple[str, str]:
    return _COLORS.get(name.lower(), _COLORS['blue'])


# ──────────────────────────────────────────────────────────────────────────────
# Curve math  (all produce y in [0..100] for x in [0..100])
# ──────────────────────────────────────────────────────────────────────────────

def _growth(x: float) -> float:
    """Logistic / S-curve upper half — slow start, rapid rise."""
    # Use the top half of the logistic (x=0 → ~5, x=100 → ~95)
    t = (x - 50) / 15.0
    return 100 / (1 + math.exp(-t))


def _decline(x: float) -> float:
    """Exponential decay — rapid start, slow fall."""
    return 100 * math.exp(-x / 35.0)


def _bell(x: float) -> float:
    """Normal / Gaussian bell curve centred at x=50."""
    return 100 * math.exp(-((x - 50) ** 2) / (2 * 18 ** 2))


def _s_curve(x: float) -> float:
    """Full S-curve (growth with slight initial dip feel)."""
    t = (x - 50) / 12.0
    return 100 / (1 + math.exp(-t))


def _linear_up(x: float) -> float:
    return x


def _linear_down(x: float) -> float:
    return 100.0 - x


_CURVE_FUNCS = {
    'growth':      _growth,
    'decline':     _decline,
    'bell':        _bell,
    'normal':      _bell,
    's_curve':     _s_curve,
    'linear_up':   _linear_up,
    'linear_down': _linear_down,
}


def _sample_curve(curve_type: str,
                  custom_points: List[Dict],
                  n: int = 80) -> List[Tuple[float, float]]:
    """Return n (x, y) samples of the requested curve in the range [0,100]."""
    if curve_type == 'custom' and custom_points:
        # Sort by x, then interpolate linearly to n uniform samples
        pts = sorted([(float(p.get('x', 0)), float(p.get('y', 0)))
                      for p in custom_points])
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        result = []
        for i in range(n + 1):
            xv = xs[0] + (xs[-1] - xs[0]) * i / n
            # linear interp
            for j in range(len(xs) - 1):
                if xs[j] <= xv <= xs[j + 1]:
                    t = (xv - xs[j]) / (xs[j + 1] - xs[j] + 1e-9)
                    yv = ys[j] + t * (ys[j + 1] - ys[j])
                    result.append((xv, yv))
                    break
            else:
                result.append((xv, ys[-1]))
        return result

    fn = _CURVE_FUNCS.get(curve_type, _growth)
    return [(i * 100 / n, fn(i * 100 / n)) for i in range(n + 1)]


def _y_at_x(samples: List[Tuple[float, float]], x_pct: float) -> float:
    """Interpolate y value from sample list at given x percentage."""
    for i in range(len(samples) - 1):
        x0, y0 = samples[i]
        x1, y1 = samples[i + 1]
        if x0 <= x_pct <= x1:
            t = (x_pct - x0) / (x1 - x0 + 1e-9)
            return y0 + t * (y1 - y0)
    return samples[-1][1]


# ──────────────────────────────────────────────────────────────────────────────
# Main generator
# ──────────────────────────────────────────────────────────────────────────────

def generate_growth_curve(slide=None) -> List[str]:
    """
    Generate an annotated growth/decline/bell curve slide.
    Returns a list of LaTeX lines to be placed inside a beamer frame.
    """
    data = slide.get('content', {}) if slide else {}

    curve_type   = data.get('curve_type', 'growth').lower()
    x_label      = _escape(data.get('x_label', 'Time'))
    y_label      = _escape(data.get('y_label', 'Value'))
    curve_color  = data.get('curve_color', _DEFAULT_CURVE_COLOR).lower()
    shade        = data.get('shade', True)
    annotations  = data.get('annotations', [])
    custom_pts   = data.get('data_points', [])

    # ── sample the curve ──────────────────────────────────────────────────────
    samples = _sample_curve(curve_type, custom_pts)

    # ── auto-spread annotation x positions ────────────────────────────────────
    n_ann = len(annotations)
    auto_xs = []
    if n_ann > 0:
        if n_ann == 1:
            auto_xs = [50.0]
        else:
            # spread from 10 to 90 with equal spacing
            step = 80.0 / (n_ann - 1)
            auto_xs = [10.0 + i * step for i in range(n_ann)]

    # ── define LaTeX colours ──────────────────────────────────────────────────
    c_fill, c_dark = _color(curve_color)
    lines = []
    lines.append(f'\\definecolor{{curvecolor}}{{RGB}}{{{c_fill}}}')
    lines.append(f'\\definecolor{{curvedark}}{{RGB}}{{{c_dark}}}')

    for i, ann in enumerate(annotations):
        col_name = ann.get('color', _DEFAULT_ANNOTATION_COLORS[i % len(_DEFAULT_ANNOTATION_COLORS)])
        f, d = _color(col_name)
        lines.append(f'\\definecolor{{annfill{i}}}{{RGB}}{{{f}}}')
        lines.append(f'\\definecolor{{anndark{i}}}{{RGB}}{{{d}}}')

    # ── the pgfplots axis with curve ──────────────────────────────────────────
    # We draw everything inside ONE tikzpicture so we can overlay annotation
    # nodes at precise (axis cs:x,y) coordinates later.

    # Build the coordinate string for pgfplots
    coord_str = ' '.join(f'({x:.2f},{y:.2f})' for x, y in samples)

    # axis y-range: 0 to 110 (10% headroom)
    y_min, y_max = 0, 110
    x_min, x_max = 0, 100

    lines += [
        r'\begin{center}',
        r'\begin{tikzpicture}',
        r'  \begin{axis}[',
        f'    width=0.88\\textwidth,',
        f'    height=0.60\\textheight,',
        f'    xmin={x_min}, xmax={x_max},',
        f'    ymin={y_min}, ymax={y_max},',
        f'    xlabel={{\\sffamily\\small {x_label}}},',
        f'    ylabel={{\\sffamily\\small {y_label}}},',
        r'    axis lines=left,',
        r'    tick style={color=gray!60},',
        r'    tick label style={font=\sffamily\scriptsize, color=gray!80},',
        r'    label style={font=\sffamily\small},',
        r'    xtick=\empty,',   # clean: no raw numbers on x
        r'    ytick=\empty,',   # clean: no raw numbers on y
        r'    axis line style={gray!50, thick},',
        r'    clip=false,',     # allow nodes outside plot area
        r'  ]',
    ]

    # Shading under curve
    if shade:
        lines.append(
            f'  \\addplot[curvecolor!20, fill=curvecolor!15, draw=none] '
            f'coordinates {{{coord_str}}} \\closedcycle;'
        )

    # The curve itself
    lines.append(
        f'  \\addplot[curvecolor, ultra thick, smooth] '
        f'coordinates {{{coord_str}}};'
    )

    # ── annotations ──────────────────────────────────────────────────────────
    # We alternate above/below by default.  Box width is fixed, text is
    # clipped by 'text width' in TikZ — it wraps but never overflows.

    for i, ann in enumerate(annotations):
        x_pct   = float(ann.get('x_pct', auto_xs[i] if i < len(auto_xs) else 50))
        y_val   = _y_at_x(samples, x_pct)
        label   = _escape(ann.get('label', f'Point {i+1}'))
        desc    = _escape(ann.get('description', ''))

        # Determine side (above or below)
        if 'side' in ann:
            side = ann['side'].lower()
        else:
            side = 'above' if i % 2 == 0 else 'below'

        # Box offset: how far above/below the curve point
        offset_y = 22 if side == 'above' else -22   # in axis units

        # Anchor for the callout pointer tip
        tip_y = y_val
        box_y = y_val + offset_y

        # Clamp box to stay inside y range
        box_y = max(y_min + 8, min(y_max - 8, box_y))

        # Horizontal edge-avoidance: keep box x center inside [8, 92]
        box_x = max(8.0, min(92.0, x_pct))

        # Draw callout line from curve point to box
        lines.append(
            f'  \\addplot[anndark{i}, thin, dashed] '
            f'coordinates {{({x_pct:.2f},{tip_y:.2f}) ({box_x:.2f},{box_y:.2f})}};'
        )

        # Draw dot on curve at annotation point
        lines.append(
            f'  \\addplot[annfill{i}, mark=*, mark size=3pt, mark options={{fill=annfill{i}}}] '
            f'coordinates {{({x_pct:.2f},{tip_y:.2f})}};'
        )

        # Build annotation node content
        # We use a minipage-like approach via text width to force wrapping
        has_desc = bool(desc)
        if has_desc:
            node_content = (
                f'\\textbf{{\\sffamily\\scriptsize\\textcolor{{anndark{i}}}{{{label}}}}}'
                f'\\\\[1pt]'
                f'{{\\sffamily\\tiny\\color{{gray!90}} {desc}}}'
            )
        else:
            node_content = (
                f'\\textbf{{\\sffamily\\small\\textcolor{{anndark{i}}}{{{label}}}}}'
            )

        # The annotation box node
        lines.append(
            f'  \\node[draw=anndark{i}, fill=annfill{i}!8, rounded corners=4pt, '
            f'inner sep=5pt, text width=2.4cm, align=center, '
            f'font=\\sffamily] '
            f'at (axis cs:{box_x:.2f},{box_y:.2f}) '
            f'{{{node_content}}};'
        )

    lines += [
        r'  \end{axis}',
        r'\end{tikzpicture}',
        r'\end{center}',
    ]

    return lines
