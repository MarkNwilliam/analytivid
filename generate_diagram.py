#!/usr/bin/env python3
"""Generate architecture diagram for Analytivid hackathon submission."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

fig, ax = plt.subplots(1, 1, figsize=(16, 10), dpi=150)
ax.set_xlim(0, 16)
ax.set_ylim(0, 10)
ax.axis('off')
fig.patch.set_facecolor('#0f172a')

# Colors
SLACK_BLUE = '#611f69'
AGENT_PURPLE = '#7c3aed'
MCP_CYAN = '#06b6d4'
PYTHON_GREEN = '#10b981'
DELIVERY_ORANGE = '#f59e0b'
WHITE = '#ffffff'
LIGHT_GRAY = '#94a3b8'
DARK_BG = '#1e293b'
CARD_BG = '#1e293b'

def draw_box(ax, x, y, w, h, color, label, sublabel='', fontsize=11, alpha=0.9):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15",
                         facecolor=color, edgecolor=color, alpha=alpha, linewidth=2)
    ax.add_patch(box)
    if sublabel:
        ax.text(x + w/2, y + h/2 + 0.15, label, ha='center', va='center',
                fontsize=fontsize, fontweight='bold', color=WHITE, family='sans-serif')
        ax.text(x + w/2, y + h/2 - 0.2, sublabel, ha='center', va='center',
                fontsize=fontsize-3, color=WHITE, alpha=0.8, family='sans-serif')
    else:
        ax.text(x + w/2, y + h/2, label, ha='center', va='center',
                fontsize=fontsize, fontweight='bold', color=WHITE, family='sans-serif')

def draw_arrow(ax, x1, y1, x2, y2, color=LIGHT_GRAY, style='->', lw=1.5):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=lw,
                               connectionstyle='arc3,rad=0'))

# Title
ax.text(8, 9.5, 'Analytivid — Architecture', ha='center', va='center',
        fontsize=20, fontweight='bold', color=WHITE, family='sans-serif')
ax.text(8, 9.1, 'AI Video Agent for Slack', ha='center', va='center',
        fontsize=13, color=LIGHT_GRAY, family='sans-serif')

# === SLACK LAYER ===
slack_box = FancyBboxPatch((0.5, 7.2), 15, 1.6, boxstyle="round,pad=0.2",
                           facecolor=SLACK_BLUE, edgecolor=SLACK_BLUE, alpha=0.15, linewidth=1.5)
ax.add_patch(slack_box)
ax.text(1.2, 8.55, 'SLACK WORKSPACE', fontsize=9, color=LIGHT_GRAY, fontweight='bold',
        family='sans-serif', alpha=0.7)

draw_box(ax, 1, 7.4, 3.5, 1.1, SLACK_BLUE, 'User Message', '"Create a training video..."', 10)
draw_box(ax, 5.5, 7.4, 3.5, 1.1, SLACK_BLUE, 'Agent Events', 'assistant_thread_started', 10)
draw_box(ax, 10, 7.4, 4.5, 1.1, SLACK_BLUE, 'Slash Commands', '/onboard · /datavideo · /ask', 10)

# === AGENT BRAIN LAYER ===
agent_box = FancyBboxPatch((0.5, 4.8), 15, 1.8, boxstyle="round,pad=0.2",
                           facecolor=AGENT_PURPLE, edgecolor=AGENT_PURPLE, alpha=0.12, linewidth=1.5)
ax.add_patch(agent_box)
ax.text(1.2, 6.35, 'AGENT BRAIN', fontsize=9, color=LIGHT_GRAY, fontweight='bold',
        family='sans-serif', alpha=0.7)

draw_box(ax, 1, 5.0, 4, 1.1, AGENT_PURPLE, 'GPT-5-mini', 'LLM Reasoning Loop', 11)
draw_box(ax, 5.8, 5.0, 3.5, 1.1, AGENT_PURPLE, 'Tool Router', '5 tools · auto-select', 10)
draw_box(ax, 10, 5.0, 4.5, 1.1, AGENT_PURPLE, 'Progress Updates', '15% → 30% → 50% → 100%', 10)

# === MCP SERVER LAYER ===
mcp_box = FancyBboxPatch((0.5, 2.6), 15, 1.8, boxstyle="round,pad=0.2",
                         facecolor=MCP_CYAN, edgecolor=MCP_CYAN, alpha=0.12, linewidth=1.5)
ax.add_patch(mcp_box)
ax.text(1.2, 4.15, 'MCP SERVER', fontsize=9, color=LIGHT_GRAY, fontweight='bold',
        family='sans-serif', alpha=0.7)

draw_box(ax, 1, 2.8, 2.8, 1.1, MCP_CYAN, 'generate_video', '72 scene types', 10)
draw_box(ax, 4.2, 2.8, 2.8, 1.1, MCP_CYAN, 'query_knowledge_base', 'ChromaDB + ONNX', 9)
draw_box(ax, 7.4, 2.8, 2.8, 1.1, MCP_CYAN, 'analyze_data', 'pandas + statistics', 10)
draw_box(ax, 10.6, 2.8, 3.5, 1.1, MCP_CYAN, 'search_workspace', 'RTS API (optional)', 10)

# === VIDEO PIPELINE LAYER ===
vid_box = FancyBboxPatch((0.5, 0.3), 9, 1.8, boxstyle="round,pad=0.2",
                         facecolor=PYTHON_GREEN, edgecolor=PYTHON_GREEN, alpha=0.12, linewidth=1.5)
ax.add_patch(vid_box)
ax.text(1.2, 1.85, 'VIDEO PIPELINE (Python)', fontsize=9, color=LIGHT_GRAY, fontweight='bold',
        family='sans-serif', alpha=0.7)

draw_box(ax, 1.2, 0.5, 2.2, 1.0, PYTHON_GREEN, 'AI Prompt', 'Slide JSON', 9)
draw_box(ax, 3.8, 0.5, 2.2, 1.0, PYTHON_GREEN, 'LaTeX/Beamer', 'pdflatex → PDF', 9)
draw_box(ax, 6.4, 0.5, 2.2, 1.0, PYTHON_GREEN, 'FFmpeg', 'PDF → MP4', 9)

# === DELIVERY LAYER ===
del_box = FancyBboxPatch((10, 0.3), 5.5, 1.8, boxstyle="round,pad=0.2",
                         facecolor=DELIVERY_ORANGE, edgecolor=DELIVERY_ORANGE, alpha=0.12, linewidth=1.5)
ax.add_patch(del_box)
ax.text(10.7, 1.85, 'DELIVERY', fontsize=9, color=LIGHT_GRAY, fontweight='bold',
        family='sans-serif', alpha=0.7)

draw_box(ax, 10.5, 0.5, 2.2, 1.0, DELIVERY_ORANGE, 'Video File', 'MP4 + thumbnail', 9)
draw_box(ax, 13, 0.5, 2, 1.0, DELIVERY_ORANGE, 'Slack Upload', 'Channel delivery', 9)

# === ARROWS ===
# Slack → Agent
draw_arrow(ax, 2.75, 7.4, 3, 6.1, SLACK_BLUE, lw=2)
draw_arrow(ax, 7.25, 7.4, 7.5, 6.1, SLACK_BLUE, lw=2)
draw_arrow(ax, 12.25, 7.4, 12.25, 6.1, SLACK_BLUE, lw=2)

# Agent → MCP
draw_arrow(ax, 3, 5.0, 2.4, 3.9, AGENT_PURPLE, lw=2)
draw_arrow(ax, 7.5, 5.0, 5.6, 3.9, AGENT_PURPLE, lw=2)
draw_arrow(ax, 7.5, 5.0, 8.8, 3.9, AGENT_PURPLE, lw=2)
draw_arrow(ax, 7.5, 5.0, 12.25, 3.9, AGENT_PURPLE, lw=2)

# MCP → Pipeline
draw_arrow(ax, 2.4, 2.8, 2.4, 1.5, MCP_CYAN, lw=2)
draw_arrow(ax, 5.6, 2.8, 4.9, 1.5, MCP_CYAN, lw=2)
draw_arrow(ax, 8.8, 2.8, 7.5, 1.5, MCP_CYAN, lw=2)

# Pipeline flow
draw_arrow(ax, 3.4, 1.0, 3.8, 1.0, WHITE, lw=1.5)
draw_arrow(ax, 6.0, 1.0, 6.4, 1.0, WHITE, lw=1.5)

# Pipeline → Delivery
draw_arrow(ax, 8.6, 1.0, 10.5, 1.0, DELIVERY_ORANGE, lw=2)
draw_arrow(ax, 12.7, 1.0, 13, 1.0, WHITE, lw=1.5)

# Delivery → Slack (feedback loop)
ax.annotate('', xy=(14, 7.4), xytext=(14.5, 1.5),
            arrowprops=dict(arrowstyle='->', color=DELIVERY_ORANGE, lw=1.5,
                           connectionstyle='arc3,rad=-0.3', linestyle='dashed'))
ax.text(15.2, 4.5, 'Video\nDelivered', ha='center', va='center', fontsize=8,
        color=DELIVERY_ORANGE, family='sans-serif', style='italic')

# Tech badges at bottom
techs = ['Azure OpenAI GPT-5-mini', 'MCP Protocol', 'LaTeX/Beamer', 'ChromaDB', 'ONNX Embeddings', 'Edge TTS', 'FFmpeg']
for i, tech in enumerate(techs):
    x = 1.5 + i * 2.05
    ax.text(x, 9.85, tech, ha='left', va='center', fontsize=7,
            color=LIGHT_GRAY, family='sans-serif', alpha=0.6,
            bbox=dict(boxstyle='round,pad=0.3', facecolor=DARK_BG, edgecolor=LIGHT_GRAY, alpha=0.3, linewidth=0.5))

plt.tight_layout(pad=0.5)
plt.savefig('/Users/mac/Desktop/slackhack/architecture_diagram.png', 
            dpi=150, bbox_inches='tight', facecolor='#0f172a', edgecolor='none')
print("Architecture diagram saved!")
