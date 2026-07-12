# Analytivid — AI Video Agent for Slack

## Text Description (for Devpost)

**Analytivid** is an AI-powered video generation agent that lives inside Slack. It turns conversations, data, and project context into professional educational videos — without leaving your workspace.

### What it does

Type a message like "Create a 10-slide training video on our Q4 sales performance" and Analytivid:
1. Understands your request using an LLM reasoning loop (GPT-5-mini)
2. Generates a structured presentation with 72+ scene types (flowcharts, comparisons, timelines, data charts, key takeaways, etc.)
3. Renders each slide as a LaTeX/Beamer PDF with themed designs
4. Compiles everything into an MP4 video with AI-generated voiceover
5. Delivers the video file directly back to your Slack channel

### How it works (Technical Architecture)

**Frontend:** Slack Agent (assistant events + slash commands)  
**Agent Brain:** Azure OpenAI GPT-5-mini with tool-calling reasoning loop  
**MCP Server:** Exposes video generation, RAG knowledge base, and data analysis tools  
**Video Pipeline:** Python → LaTeX/Beamer → pdflatex → PDF → image frames → FFmpeg MP4  
**Voiceover:** Edge TTS (en-US-GuyNeural) with AI-written narration scripts  
**RAG System:** ChromaDB + ONNX MiniLM-L6-v2 local embeddings for workspace knowledge  

**Key Technologies Used:**
- **MCP Server Integration** — Tools exposed via Model Context Protocol for agent reasoning
- **Slack AI Capabilities** — Agent pattern with `assistant_thread_started` events, LLM reasoning loop with 5 tools (search_workspace, query_knowledge_base, generate_video, analyze_data, list_templates)
- **72 Scene Types** — From intro slides to fishbone diagrams, Gantt charts, Venn diagrams, code explainers, and more
- **17 Business Templates** — Weekly reports, project status, sprint demos, training modules, data analysis, competitive analysis
- **Two-Stage Data Pipeline** — Dedicated data analysis agent generates insights, then a video agent visualizes them

### What makes it unique

- **No context switching** — Generate videos without leaving Slack
- **Enterprise-ready** — Designed for teams that already use Slack for communication
- **Professional output** — LaTeX-rendered slides with themed designs, not generic templates
- **AI-written narration** — Professional voiceover scripts, not AI slop
- **Real-time progress** — Granular percentage updates during generation (15%→30%→50%→...→100%)

### Track

**Build a New Slack Agent** — This is a new Slack agent using MCP server integration and Slack AI capabilities to automate video creation workflows inside Slack.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        SLACK WORKSPACE                           │
│                                                                  │
│  User: "Create a training video on Q4 sales"                    │
│         │                                                        │
│         ▼                                                        │
│  ┌──────────────────┐                                            │
│  │  Slack Agent      │  ← assistant_thread_started events        │
│  │  (app.js)         │  ← slash commands (/datavideo, /ask)     │
│  └────────┬─────────┘                                            │
│           │                                                      │
└───────────┼──────────────────────────────────────────────────────┘
            │
            ▼
┌───────────────────────────────────────────────────────────────┐
│                    AGENT BRAIN (agent-brain.js)                 │
│                                                                │
│  Azure OpenAI GPT-5-mini reasoning loop                       │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  Tools available:                                         │ │
│  │  1. search_workspace  — RTS API (optional)               │ │
│  │  2. query_knowledge_base — RAG via MCP                   │ │
│  │  3. generate_video    — Full video pipeline via MCP      │ │
│  │  4. analyze_data      — CSV/Excel analysis via MCP       │ │
│  │  5. list_templates    — Available video templates         │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  Progress updates posted to Slack during generation:           │
│  "15% — Writing script..." → "50% — Building visuals..."      │
│  → "100% — Video delivered!"                                   │
└───────────┬───────────────────────────────────────────────────┘
            │
            ▼
┌───────────────────────────────────────────────────────────────┐
│                    MCP SERVER (mcp-server.js)                   │
│                                                                │
│  Exposes tools via Model Context Protocol:                     │
│  • generate_video    → Python pipeline                         │
│  • query_knowledge_base → ChromaDB + ONNX embeddings          │
│  • analyze_data      → pandas data analysis                   │
└───────┬───────────────┬───────────────────┬───────────────────┘
        │               │                   │
        ▼               ▼                   ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────────────┐
│ VIDEO PIPE   │ │ RAG SYSTEM   │ │ DATA ANALYSIS        │
│ (Python)     │ │ (Python)     │ │ (Python)             │
│              │ │              │ │                      │
│ AI generates │ │ ChromaDB     │ │ pandas + statistics  │
│ slide JSON   │ │ local ONNX   │ │ Generates insights   │
│     │        │ │ embeddings   │ │ then video           │
│     ▼        │ │ 500-word     │ │                      │
│ 72 scene     │ │ chunks       │ └──────────────────────┘
│ types        │ └──────────────┘
│     │        │
│     ▼        │
│ LaTeX/Beamer │
│ rendering    │
│     │        │
│     ▼        │
│ pdflatex →   │
│ PDF frames   │
│     │        │
│     ▼        │
│ FFmpeg →     │
│ MP4 video    │
│ + thumbnail  │
└──────┬───────┘
       │
       ▼
┌──────────────────────────────────────────────────────────────┐
│                    SLACK DELIVERY                              │
│                                                               │
│  Video file uploaded to channel                               │
│  Thumbnail generated                                          │
│  "✅ 100% — Video delivered!" message                        │
│  Download link provided                                       │
└──────────────────────────────────────────────────────────────┘
```

---

## Key Features Summary

1. **Natural Language → Video** — Describe what you want, get a professional video
2. **72 Scene Types** — Flowcharts, timelines, data charts, comparisons, code explainers, mindmaps, fishbone diagrams, and more
3. **17 Business Templates** — Pre-built templates for reports, training, product launches, data analysis
4. **AI Voiceover** — Professional narration scripts with cohesive flow between slides
5. **Two-Stage Data Pipeline** — Analyze data first, then visualize insights as video
6. **RAG Knowledge Base** — Index workspace files for context-aware video generation
7. **Real-time Progress** — Granular updates during video generation
8. **LaTeX Quality** — Beamer-rendered slides with themed designs (6 color themes)
9. **Adaptive Layout** — Context-aware text wrapping, overflow protection, collision avoidance
10. **Slack-Native** — Agent events, slash commands, file uploads — no external UI needed

---

## Sandbox Access

- **Slack Workspace:** testhackagent
- **Bot:** @Analytivid (ID: B0BDNQBPP41)
- **Server:** http://40.121.34.142:3000
- **Slack Event Subscription URL:** http://40.121.34.142:3000/slack/events
