# Plan: Two-Stage Data Analysis Pipeline

## Goal
Separate data analysis from general video generation. Create a dedicated data analysis agent with its own context window, then pipe its structured output into the video generator. Route automatically based on Slack event type.

## Current Architecture (Problem)
```
Slack → app.js → mcp-server.js → run.py (monolithic)
                                        ↓
                              ┌─ onboarding: RAG → AI prompt → video
                              ├─ data_video: hardcoded 3-slide template (no AI)
                              └─ analyze_and_generate: data_analyzer → chart slides (no voiceover depth)
```

All three paths share one `run.py` orchestrator. Data analysis gets no dedicated AI context, no RAG augmentation, and the `generate_data_video` path is a hardcoded placeholder.

## Target Architecture
```
Slack → app.js → mcp-server.js
                    ↓
              ┌─────────────────────┐
              │  ROUTING LAYER      │
              │  (detect event type)│
              └──────┬──────┬───────┘
                     │      │
            ┌────────┘      └────────┐
            ↓                        ↓
   GENERAL PIPELINE          DATA PIPELINE
   (existing)                (new, separate context)
            │                        │
   RAG → AI prompt →         Data Agent (own prompt)
   Video JSON                ↓
                     Insights JSON (structured)
                     ↓
                     Video Generator (reuses existing renderer)
                     ↓
                     Data Analysis Video
```

## Implementation Plan

### Step 1: Create `videogen/data_agent.py` — Dedicated Data Analysis Agent

**New file.** A standalone agent with its own system prompt, separate from the general video AI.

```python
def analyze_dataset(data_rows, title, context=""):
    """
    Stage 1: Analyze data and produce structured insights.
    Returns: dict with keys:
        - insights: list of finding dicts
        - chart_specs: list of chart specifications
        - summary: overall narrative
        - recommendations: actionable takeaways
    """
```

**System prompt** (separate context window):
- Role: "Senior data analyst"
- Input: pandas DataFrame summary (head, describe, dtypes, nulls, correlations)
- Output: Structured JSON with:
  - Key metrics and stats
  - Trend identification
  - Anomaly detection
  - Comparisons between columns
  - 3-5 chart specifications (type, columns, title, insights)
  - Narrative summary (2-3 paragraphs)
  - Recommendations

Uses Azure OpenAI with `response_format={"type": "json_object"}`. Separate from the general video SYSTEM_PROMPT.

### Step 2: Create `videogen/data_video_generator.py` — Data Video Orchestrator

**New file.** Chains Stage 1 (analysis) → Stage 2 (video generation).

```python
def generate_data_analysis_video(data_rows, title, description=""):
    """
    Full pipeline: analyze data → generate insights → create video.
    Returns: path to generated MP4
    """
```

Flow:
1. Call `data_agent.analyze_dataset(data_rows, title)` → insights JSON
2. Build a video prompt from insights (not raw data):
   - Chart slides from `chart_specs`
   - Narrative slides from `summary` (using `content_layout`, `bullet`, `stats_highlight`)
   - Insight slides from `insights` (using `comparison`, `stats_highlight`, `key_takeaways`)
   - Recommendation slide (using `checklist`)
3. Call `generate_json_with_ai(enriched_prompt)` with the DATA VIDEO template
4. Render charts via `chart_generator.generate_chart_from_spec()`
5. Inject chart images into slide content
6. Return assembled video JSON (same format as general pipeline)

### Step 3: Update `videogen/run.py` — Route to New Pipeline

**Modify** `build_slides_from_args()`:

```python
# BEFORE:
if action == "analyze_and_generate_video":
    chart_slides = generate_chart_slides(data_rows, title)
    slides = [intro, *chart_slides, summary]

# AFTER:
if action == "analyze_and_generate_video":
    from data_video_generator import generate_data_analysis_video
    result = generate_data_analysis_video(data_rows, title, description)
    return result  # already includes video JSON
```

Keep `generate_onboarding_video` path unchanged. Remove or deprecate `generate_data_video` (the hardcoded 3-slide placeholder).

### Step 4: Update `videogen/simple_video_generator_ai.py` — Add Data Video Template

**Modify** `SYSTEM_PROMPT` to add template #8:

```python
8. DATA ANALYSIS: intro → stats_highlight (key metrics) → bar_chart_horizontal/data_chart → 
   comparison (period-over-period or segment) → key_takeaways (findings) → 
   checklist (recommendations) → bullet (summary)
```

Add data-specific rules:
- "For data analysis videos, cite specific numbers from the analysis"
- "Connect insights across slides (reference earlier findings)"
- "Use stats_highlight for key metrics, comparison for before/after or segment analysis"

### Step 5: Update `app.js` — Detect Data Files and Route

**Modify** `file_shared` event handler (lines 159-206):

Currently, file_shared only indexes into RAG and previews. Add:
- If file is `.csv` or `.xlsx`: after indexing, check if user also provided a description
- If description provided: trigger `analyze_and_generate_video` automatically
- If no description: just index and preview (current behavior)

**Modify** `/datavideo` slash command (lines 108-124):

Currently calls `generate_data_video` (the placeholder). Change to call `analyze_and_generate_video` with proper data parsing:
- Parse the uploaded file
- Extract rows
- Pass to new pipeline

### Step 6: Update `mcp-server.js` — No changes needed

The existing `analyze_and_generate_video` tool (lines 75-85) already accepts `{title, data_rows}`. The routing change happens in `run.py`, not in MCP.

## Files Modified

| File | Change |
|------|--------|
| `videogen/data_agent.py` | **NEW** — Dedicated data analysis agent |
| `videogen/data_video_generator.py` | **NEW** — Two-stage orchestrator |
| `videogen/run.py` | Route `analyze_and_generate_video` to new pipeline |
| `videogen/simple_video_generator_ai.py` | Add data video template + rules |
| `app.js` | Update `/datavideo` to use new pipeline |

## Files NOT Modified

| File | Why |
|------|-----|
| `mcp-server.js` | Already routes correctly |
| `data_analyzer.py` | Reused by data_agent.py for DataFrame stats |
| `chart_generator.py` | Reused by data_video_generator.py |
| `rag_system.py` | Available if needed for data context |
| `scenes/*` | All 72 scene types already work |

## Token Budget

| Component | Tokens |
|-----------|--------|
| Data Agent system prompt | ~1,500 |
| DataFrame summary input | ~500-1,000 |
| Data Agent output (insights JSON) | ~800-1,200 |
| Video Generator system prompt | ~5,000-7,000 |
| Enriched video prompt (from insights) | ~1,000-1,500 |
| Video Generator output (12-18 slides) | ~4,000-6,000 |
| **Total across two calls** | ~13,000-17,000 |

Each AI call stays well within context limits. The data analysis gets its own dedicated context window, and the video generator gets structured insights instead of raw data.
