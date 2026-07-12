# Analytivid

**Type a message in Slack. Get a professional video back.**

[![Slack Agent Builder Challenge](https://img.shields.io/badge/Slack%20Agent%20Builder%20Challenge-blue)](https://slackhack.devpost.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## What it does

You send a message like _"Create a 10-slide training video on our Q4 sales performance"_ in Slack. Analytivid:

1. Understands your request using an AI reasoning loop
2. Searches your workspace for relevant context
3. Generates a structured presentation with 72+ scene types
4. Renders each slide as a professional LaTeX frame
5. Compiles everything into an MP4 video with AI voiceover
6. Delivers the video back to your Slack channel

No leaving Slack. No opening PowerPoint. No screen recording. Just type and get a video.

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/MarkNwilliam/analytivid.git
cd analytivid

# 2. Install dependencies
npm install
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your Slack and Azure OpenAI credentials

# 4. Start the bot
node app.js
```

## Architecture

```
Slack Workspace
    │
    ▼
┌─────────────────────┐
│   Slack Agent (JS)  │  ← assistant events, DMs, slash commands, file uploads
│   app.js            │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│   Agent Brain       │  ← GPT-5-mini with 5 tools
│   agent-brain.js    │
└────────┬────────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌────────────┐
│ MCP    │ │ Slack RTS  │  ← workspace search
│ Server │ │ API        │
└───┬────┘ └────────────┘
    │
    ▼
┌─────────────────────┐
│  Video Pipeline     │  ← Python
│  72 scene types     │
│  LaTeX → PDF → MP4  │
│  AI voiceover       │
└─────────────────────┘
```

## How it works

### The Agent Loop

When you send a message, the agent brain (GPT-5-mini) decides which tools to call:

- **`search_workspace`** — Find relevant messages/files in your Slack workspace
- **`query_knowledge_base`** — Search indexed project files (RAG with ChromaDB)
- **`generate_video`** — Create a video from a structured scene list
- **`analyze_data`** — Analyze CSV/Excel data and generate insights
- **`list_templates`** — Show available business video templates

### The Video Pipeline

```
AI writes JSON scene list
    → Python generates LaTeX for each scene
    → pdflatex compiles each to PDF
    → PDF converted to PNG frames
    → FFmpeg stitches frames + audio → MP4
```

### 72 Scene Types

| Category | Scenes |
|----------|--------|
| Data & Charts | Bar chart, line chart, pie chart, scatter plot, heatmap, waterfall, Gantt |
| Structure | Flowchart, process flow, timeline, org chart, hierarchy tree |
| Comparison | Before/after, pros/cons, Venn diagram, comparison table, SWOT |
| Content | Title, bullet list, key takeaways, callout, quote, code snippet |
| Analysis | Fishbone diagram, mind map, matrix, funnel, radar chart |
| Special | Intro, outro, team roster, FAQ, milestone tracker, metric dashboard |

### 17 Business Templates

Weekly report, project status, sprint demo, training module, onboarding, data analysis, competitive analysis, market research, customer story, product launch, team update, KPI dashboard, process documentation, risk assessment, OKR review, incident report, hiring pipeline.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent | Node.js + Slack Bolt |
| AI | Azure OpenAI GPT-5-mini |
| MCP | Model Context Protocol server |
| Video | Python + LaTeX/Beamer + FFmpeg |
| Voice | Edge TTS (en-US-GuyNeural) |
| RAG | ChromaDB + ONNX MiniLM-L6-v2 |
| Search | Slack Real-Time Search API |

## Configuration

All configuration is via environment variables. See `.env.example` for the full list.

| Variable | Description |
|----------|-------------|
| `SLACK_BOT_TOKEN` | Slack bot OAuth token |
| `SLACK_APP_TOKEN` | Slack app-level token (for socket mode) |
| `SLACK_SIGNING_SECRET` | Slack request signing secret |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API key |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI resource endpoint |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | Model deployment name (default: gpt-5-mini) |

## Testing

```bash
npm test              # Run all JS tests
npm run test:python   # Run Python tests
npm run test:all      # Run everything
```

## Slash Commands

| Command | Description |
|---------|-------------|
| `/onboard <title> \| <topic>` | Generate onboarding/training video |
| `/datavideo <title> \| <desc>` | Generate data analysis video |
| `/ask <question>` | Query the knowledge base |
| `/index` | Index project files for RAG |
| `/analytivid` | Show help and commands |

## Project Structure

```
analytivid/
├── app.js                    # Slack agent entry point
├── agent-brain.js            # LLM reasoning loop with tool calling
├── agent-tools.js            # Tool implementations (search, RAG, video gen)
├── mcp-server.js             # MCP server exposing tools
├── usage-tracker.js          # Usage analytics
├── videogen/
│   ├── scenes/
│   │   ├── design_system.py  # Themes, fonts, wrapping, spacing
│   │   ├── intro.py          # Title/intro slides
│   │   ├── flowchart.py      # Flowchart diagrams
│   │   ├── timeline.py       # Timeline visualizations
│   │   ├── bullet.py         # Bullet point slides
│   │   ├── data_chart.py     # Data visualization
│   │   ├── comparison.py     # Before/after, pros/cons
│   │   └── ...               # 72 scene types total
│   ├── simple_video_generator.py     # LaTeX renderer + video assembler
│   ├── simple_video_generator_ai.py  # AI prompt with templates
│   ├── data_agent.py                 # Stage 1: data analysis
│   ├── data_analyzer.py              # Data → chart specifications
│   ├── data_video_generator.py       # Stage 2: insights → video
│   └── run.py                        # Entry point
├── test-unit.js              # Unit tests
├── test-agent-tools.js       # Agent tool tests
├── test_design_system.py     # Python design system tests
├── SUBMISSION.md             # Hackathon submission
└── README.md
```

## License

MIT
