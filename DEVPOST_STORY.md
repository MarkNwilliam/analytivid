# Analytivid — About the Project

## Inspiration

Every week, teams spend hours creating the same types of videos — onboarding decks for new hires, weekly status reports, data analysis presentations, training modules. The tools exist (PowerPoint, Canva, Loom) but they all require you to leave whatever you're already doing, open a new app, and manually build everything from scratch.

We asked: **what if the video came to you?**

Most teams already live in Slack. Messages, files, data, decisions — it all happens there. So we built Analytivid to sit inside Slack and turn those conversations, data files, and project context into professional videos. You send a message, you get a video back. No context switching.

The Slack Agent Builder Challenge was the perfect opportunity because the entire product IS a Slack agent — it's not a Slack integration bolted onto something else. It lives in your threads, reads your workspace, and delivers results where your team already is.

## What I Learned

**LLM tool-calling is surprisingly powerful for orchestration.** We built an agent reasoning loop where GPT-5-mini decides which tools to call — search the workspace, query the knowledge base, analyze data, generate video. Watching the AI break down "Create a Q4 sales video" into: search for sales data → query knowledge base for context → generate video with 10 slides → compile with LaTeX → deliver MP4 — that was genuinely cool.

**LaTeX for video generation was an unconventional choice that paid off.** Most people use web canvases or PowerPoint templates. We render each slide as a LaTeX/Beamer frame, compile it to PDF, extract images, and stitch them into video with FFmpeg. The result is crisp, professional, and consistent — no web rendering weirdness.

**The two-stage data pipeline solved a real problem.** Early on, trying to analyze data AND generate video in one AI call produced mediocre results. Splitting it into a dedicated data analysis agent (Stage 1) and a separate video generation agent (Stage 2) dramatically improved quality. Each AI call has a single, clear job.

**MCP (Model Context Protocol) makes tool exposure elegant.** Instead of tightly coupling our tools to the AI, we exposed them via an MCP server. This means any MCP-compatible AI can use our video generation, RAG, and data analysis tools. The architecture is future-proof.

**Context-aware text wrapping in LaTeX is harder than it sounds.** Different slide types need different wrapping strategies — bullet items wrap at 45 characters, paragraphs at 65, labels at 25. We built a whole system of wrapping functions and spacing constants to handle this. One missing `tcolorbox` package broke 5 scene types and we didn't catch it for days.

## How I Built It

### Architecture

The system has four layers:

1. **Slack Agent (Node.js)** — Listens for assistant events, DMs, slash commands, and file uploads. Routes everything through an LLM reasoning loop.

2. **Agent Brain (GPT-5-mini)** — An LLM with 5 tools: `search_workspace`, `query_knowledge_base`, `generate_video`, `analyze_data`, `list_templates`. It reasons about what the user wants and calls the right tools.

3. **MCP Server** — Exposes video generation, RAG knowledge base, and data analysis as MCP tools. Decouples the AI from the implementation.

4. **Video Pipeline (Python)** — 72 scene types → LaTeX/Beamer → pdflatex → PDF → image frames → FFmpeg MP4 with AI voiceover.

### The Video Pipeline

```
User message → AI writes structured JSON scene list → Python generates LaTeX for each scene →
pdflatex compiles each to PDF → PDF converted to PNG frames → FFmpeg stitches frames + audio → MP4
```

Each scene type is a separate Python module (flowchart, timeline, comparison, data chart, etc.) that takes structured data and outputs valid LaTeX. A design system ensures consistent theming across all 72 types.

### Key Features

- **72 scene types** — From intro slides to fishbone diagrams, Gantt charts, Venn diagrams, code explainers, waterfall charts, and more
- **17 business templates** — Weekly reports, sprint demos, training modules, competitive analysis, data analysis
- **RAG knowledge base** — ChromaDB + ONNX MiniLM-L6-v2 local embeddings index project files for context-aware generation
- **Two-stage data pipeline** — Upload CSV/Excel → dedicated analysis agent generates insights → video agent visualizes them
- **AI voiceover** — Edge TTS with professional narration scripts
- **Real-time progress** — Granular percentage updates during generation (15%→30%→50%→...→100%)
- **Workspace search** — Uses Slack's Real-Time Search API to find relevant context from your team's conversations

### Slack Integration

- **Agent pattern** — Responds to `assistant_thread_started` events, works in threads
- **Slash commands** — `/onboard`, `/datavideo`, `/ask`, `/index`
- **File uploads** — Drag a CSV/Excel file into a thread, get a data analysis video
- **Block Kit UI** — Progress messages, video delivery with thumbnails and action buttons

## Challenges I Faced

**The `tcolorbox` nightmare.** Five scene types broke silently because `tcolorbox` wasn't in the LaTeX preamble. The error messages from pdflatex were cryptic. It took systematic testing of all 72 scenes to find the missing package.

**GPT-5-mini API quirks.** The model doesn't support `temperature` (only default=1), requires `max_completion_tokens` instead of `max_tokens`, and certain API versions don't support certain parameters. We hit these one at a time in production, each causing a crash.

**Text overflow in LaTeX frames.** When AI-generated content is too long for a slide, it overflows and compiles fail. We built a context-aware wrapping system with per-scene-type character limits and an overflow protection function that wraps text in `adjustbox` when it's too long.

**The "analogy this is like" voiceover problem.** Early AI-generated narration scripts kept using filler phrases like "This is like..." which sounded terrible as voiceover. Rewriting the prompt to enforce professional narration style was a small change with huge impact.

**Making the agent stop generating videos in loops.** Without a hard guard, the LLM would call `generate_video` multiple times in the same thread. Adding a rule that removes `generate_video` from available tools after the first call fixed this.

**Convincing the bot to respond to non-mention messages in threads.** The bot initially only responded when @mentioned. Adding thread state tracking and making it respond to any message in a thread it's already participating in was essential for natural conversation flow.
