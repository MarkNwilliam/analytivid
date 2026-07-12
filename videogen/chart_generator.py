"""
Chart generator: renders charts from data using matplotlib.
Outputs PNG images that get embedded into video scenes.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path
import io
import os

CHART_DIR = Path(__file__).parent / "chart_output"
CHART_DIR.mkdir(exist_ok=True)

# Color palettes
PALETTES = {
    "professional": ["#2E86AB", "#A23B72", "#F18F01", "#C73E1D", "#3B1F2B"],
    "pastel": ["#FFB5A7", "#FCD5CE", "#F8EDEB", "#F9DCC4", "#FEC89A"],
    "vivid": ["#FF006E", "#FB5607", "#FFBE0B", "#3A86FF", "#8338EC"],
    "ocean": ["#0077B6", "#00B4D8", "#90E0EF", "#023E8A", "#48CAE4"],
}


def pick_palette(style="professional"):
    return PALETTES.get(style, PALETTES["professional"])


def generate_bar_chart(df, x_col, y_col, title, filename, palette="professional",
                       xlabel=None, ylabel=None, horizontal=False):
    colors = pick_palette(palette)
    fig, ax = plt.subplots(figsize=(10, 6))
    values = df[y_col].values
    labels = df[x_col].values.astype(str)

    if horizontal:
        bars = ax.barh(labels, values, color=colors[:len(labels)])
        for bar, v in zip(bars, values):
            ax.text(v + max(values) * 0.01, bar.get_y() + bar.get_height() / 2,
                    f'{v:,.0f}', va='center', fontsize=11)
    else:
        bars = ax.bar(labels, values, color=colors[:len(labels)])
        for bar, v in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, v + max(values) * 0.01,
                    f'{v:,.0f}', ha='center', fontsize=11)

    ax.set_title(title, fontsize=16, fontweight='bold', pad=15)
    ax.set_xlabel(xlabel or x_col, fontsize=12)
    ax.set_ylabel(ylabel or y_col, fontsize=12)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='x', labelsize=10)
    ax.tick_params(axis='y', labelsize=10)
    plt.tight_layout()
    path = CHART_DIR / filename
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return str(path)


def generate_pie_chart(df, label_col, value_col, title, filename, palette="professional"):
    colors = pick_palette(palette)
    fig, ax = plt.subplots(figsize=(8, 8))
    labels = df[label_col].values.astype(str)
    values = df[value_col].values
    wedges, texts, autotexts = ax.pie(
        values, labels=labels, autopct='%1.1f%%',
        colors=colors[:len(labels)], startangle=90,
        textprops={'fontsize': 12}
    )
    for t in autotexts:
        t.set_fontweight('bold')
    ax.set_title(title, fontsize=16, fontweight='bold', pad=15)
    plt.tight_layout()
    path = CHART_DIR / filename
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return str(path)


def generate_line_chart(df, x_col, y_cols, title, filename, palette="professional",
                        xlabel=None, ylabel=None):
    colors = pick_palette(palette)
    fig, ax = plt.subplots(figsize=(10, 6))
    x = df[x_col].values.astype(str)
    if isinstance(y_cols, str):
        y_cols = [y_cols]
    if not y_cols:
        return None
    for i, col in enumerate(y_cols):
        ax.plot(x, df[col].values, marker='o', linewidth=2.5,
                color=colors[i % len(colors)], label=col, markersize=6)
    ax.set_title(title, fontsize=16, fontweight='bold', pad=15)
    ax.set_xlabel(xlabel or x_col, fontsize=12)
    ax.set_ylabel(ylabel or y_cols[0], fontsize=12)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.legend(fontsize=11)
    ax.tick_params(axis='x', labelsize=10)
    plt.tight_layout()
    path = CHART_DIR / filename
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    return str(path)


def generate_chart_from_spec(chart_spec, data):
    """
    Generate a chart from a spec dict (as produced by the AI).
    chart_spec: { "type": "bar"|"pie"|"line",
                   "x_column": "...", "y_column": "...",
                   "title": "...", "insights": [...] }
    data: list of dicts (rows)
    """
    df = pd.DataFrame(data)
    chart_type = chart_spec.get("type", "bar")
    x_col = chart_spec.get("x_column")
    y_col = chart_spec.get("y_column")
    y_cols = chart_spec.get("y_columns", [y_col] if y_col else [])
    title = chart_spec.get("title", "Chart")
    filename = f"{chart_type}_{hash(title)}.png"
    style = chart_spec.get("style", "professional")

    if chart_type == "bar" and len(y_cols) > 1:
        return generate_line_chart(df, x_col, y_cols, title, filename, style)
    elif chart_type == "bar":
        return generate_bar_chart(df, x_col, y_col, title, filename, style)
    elif chart_type == "pie":
        return generate_pie_chart(df, x_col, y_col, title, filename, style)
    elif chart_type == "line":
        return generate_line_chart(df, x_col, y_cols, title, filename, style)
    elif chart_type == "horizontal_bar":
        if len(y_cols) > 1:
            return generate_line_chart(df, x_col, y_cols, title, filename, style)
        return generate_bar_chart(df, x_col, y_col, title, filename, style, horizontal=True)
    else:
        return generate_bar_chart(df, x_col, y_col, title, filename, style)
