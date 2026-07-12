"""
Data Video Generator — two-stage pipeline for data analysis videos.
Stage 1: data_agent.analyze_dataset() → structured insights
Stage 2: insights → video prompt → generate_json_with_ai() → video JSON

Separate context window from the general video generator.
"""

import json
import os
import tempfile
import shutil

from data_agent import analyze_dataset, analyze_dataset_fallback


def _build_video_prompt(analysis, title="", description=""):
    """
    Convert structured insights from Stage 1 into a video generation prompt
    for Stage 2 (the video AI). Uses the FULL scene library for rich storytelling.
    """
    prompt_parts = []

    if title:
        prompt_parts.append(f"VIDEO TITLE: {title}")
    if description:
        prompt_parts.append(f"CONTEXT: {description}")

    # Summary as the narrative foundation
    if analysis.get("summary"):
        prompt_parts.append(f"\nDATA ANALYSIS SUMMARY:\n{analysis['summary']}")

    # Key metrics — these become stats_highlight slides
    if analysis.get("key_metrics"):
        metrics_str = "\n".join(
            f"- {m['label']}: {m['value']} ({m.get('context', '')})"
            for m in analysis["key_metrics"][:6]
        )
        prompt_parts.append(f"\nKEY METRICS:\n{metrics_str}")

    # Insights — these become insight slides
    if analysis.get("insights"):
        insights_str = "\n".join(
            f"- {i['title']}: {i['finding']} — {i.get('significance', '')}"
            for i in analysis["insights"][:5]
        )
        prompt_parts.append(f"\nKEY INSIGHTS:\n{insights_str}")

    # Chart specs — tell the video AI what charts to create
    if analysis.get("chart_specs"):
        charts_str = "\n".join(
            f"- {c['chart_type']} chart: {c['title']} (x={c.get('x_column', '')}, y={c.get('y_column', c.get('y_columns', ''))})"
            for c in analysis["chart_specs"][:4]
        )
        prompt_parts.append(f"\nCHARTS TO INCLUDE:\n{charts_str}")

    # Comparisons — these become comparison/before_after slides
    if analysis.get("comparisons"):
        comps_str = "\n".join(
            f"- {c['title']}: {', '.join(c['items'][:3])} → {c.get('winner', '')}"
            for c in analysis["comparisons"][:3]
        )
        prompt_parts.append(f"\nCOMPARISONS:\n{comps_str}")

    # Recommendations — these become checklist slides
    if analysis.get("recommendations"):
        recs_str = "\n".join(f"- {r}" for r in analysis["recommendations"][:4])
        prompt_parts.append(f"\nRECOMMENDATIONS:\n{recs_str}")

    prompt_parts.append("""
You are creating a DATA ANALYSIS EXPLAINER VIDEO — not just charts, but a story that teaches the audience what the data means. Use the FULL variety of scene types to make it engaging and educational.

SCENE STORYTELLING FRAMEWORK (use in this order):

1. INTRO: "intro" — Title slide with the analysis topic.

2. CONTEXT SETTING (pick 1-2):
   - "definition_card" — Explain what the dataset is about, key terms, what the metrics mean
   - "content_layout" — Narrate the data collection process, methodology, or background
   - "architecture_diagram" — Show the data pipeline or system being analyzed (e.g. "Raw Data → Cleaned → Analyzed → Insights")
   - "flowchart" — Explain the analysis process or decision flow

3. THE BIG PICTURE (pick 1):
   - "stats_highlight" — Show 3-4 headline numbers (totals, averages, growth rates)
   - "bullet" — High-level narrative summary of what we're looking at

4. DEEP DIVE CHARTS (use 2-3):
   - "data_chart" or "bar_chart_horizontal" — For each chart specification above
   - After EACH chart, follow with an explanation slide:
     - "definition_card" — Explain what this specific metric means and why it matters
     - "comparison" — Break down the chart data in tabular form
     - "before_after" — If there's a before/after or period comparison

5. RELATIONSHIPS & PATTERNS (pick 1-2):
   - "mindmap_2level" — Show how metrics relate to each other
   - "venn_diagram" — Show overlapping segments or categories
   - "circular_smart" — Show cyclical patterns (e.g. seasonal trends)
   - "network_diagram" — Show connections between data points

6. KEY FINDINGS (pick 1):
   - "key_takeaways" — Summarize the 3-5 most important insights
   - "bullet" — Narrative walkthrough of findings

7. RECOMMENDATIONS & NEXT STEPS (pick 1):
   - "checklist" — Actionable recommendations from the analysis
   - "priority_diagram" — Rank recommendations by impact/urgency

8. EXPERT INSIGHT (pick 1):
   - "quote_callout" — Important takeaway or expert perspective
   - "stats_highlight" — Final impact numbers

9. SUMMARY: "bullet" — Recap and closing.

VOICEOVER RULES:
- Each voiceover: 150-250 words with concrete examples and implications
- Cite SPECIFIC numbers from the data — "Revenue grew 23% to $1.2M" not "Revenue grew"
- Connect insights across slides — "As we saw in the chart, Region A leads with..."
- Explain like a human analyst presenting to leadership — clear, specific, actionable
- Use analogies to make numbers relatable — "That's like gaining 1,000 customers every month"
- Target: 10-15 slides for a rich, story-driven data video
- NEVER repeat the same scene type twice in a row
""")

    return "\n".join(prompt_parts)


def _inject_chart_images(slides, data_rows, chart_specs):
    """
    For slides with scene='data_chart', generate the actual chart images
    and inject the chart_image path into the slide content.
    """
    try:
        from chart_generator import generate_chart_from_spec
    except ImportError:
        return slides

    for slide in slides:
        if slide.get("scene") != "data_chart":
            continue

        content = slide.get("content", {})
        chart_type = content.get("chart_type", "bar")
        x_col = content.get("x_column", "")
        y_col = content.get("y_column", "")
        y_cols = content.get("y_columns", [])
        chart_title = content.get("chart_title", slide.get("title", "Chart"))

        chart_spec = {
            "type": chart_type,
            "x_column": x_col,
            "y_column": y_col,
            "y_columns": y_cols,
            "title": chart_title,
        }

        try:
            chart_path = generate_chart_from_spec(chart_spec, data_rows)
            if chart_path and os.path.exists(chart_path):
                # Copy to temp_video_assets for the renderer
                dest_dir = "temp_video_assets"
                os.makedirs(dest_dir, exist_ok=True)
                dest_path = os.path.join(dest_dir, os.path.basename(chart_path))
                shutil.copy2(chart_path, dest_path)
                content["chart_image"] = dest_path
                slide["content"] = content
        except Exception as e:
            print(f"[data_video] Chart generation failed for '{chart_title}': {e}")

    return slides


def generate_data_analysis_video(data_rows, title="", description=""):
    """
    Full two-stage pipeline: analyze data → generate video JSON.

    Stage 1: Dedicated data agent analyzes the dataset (own context window)
    Stage 2: Video AI generates slides from structured insights (separate context)

    Args:
        data_rows: list of dicts (rows from CSV/Excel)
        title: video title
        description: optional context about the data

    Returns:
        dict with keys: title, author, title_voiceover, slides
    """
    # ── Stage 1: Data Analysis (own context window) ──
    print("[data_video] Stage 1: Analyzing dataset...")
    try:
        analysis = analyze_dataset(data_rows, title=title, context=description)
    except Exception as e:
        print(f"[data_video] AI analysis failed, using fallback: {e}")
        analysis = analyze_dataset_fallback(data_rows, title=title)

    print(f"[data_video] Analysis complete: {len(analysis.get('insights', []))} insights, "
          f"{len(analysis.get('chart_specs', []))} charts, "
          f"{len(analysis.get('recommendations', []))} recommendations")

    # ── Stage 2: Video Generation (separate context window) ──
    print("[data_video] Stage 2: Generating video slides...")
    video_prompt = _build_video_prompt(analysis, title=title, description=description)

    try:
        from simple_video_generator_ai import generate_json_with_ai
        video_json = generate_json_with_ai(video_prompt)
    except Exception as e:
        print(f"[data_video] Video AI failed, building slides from analysis: {e}")
        video_json = _build_slides_from_analysis(analysis, title=title)

    # Ensure required structure
    slides = video_json.get("slides", [])
    if not slides:
        video_json = _build_slides_from_analysis(analysis, title=title)
        slides = video_json.get("slides", [])

    # ── Stage 2b: Generate chart images for data_chart slides ──
    chart_specs = analysis.get("chart_specs", [])
    slides = _inject_chart_images(slides, data_rows, chart_specs)

    # ── Assemble final video JSON ──
    result = {
        "title": title or analysis.get("title", "Data Analysis"),
        "author": "Analytivid",
        "title_voiceover": title or analysis.get("title", "Data Analysis"),
        "slides": slides
    }

    print(f"[data_video] Video ready: {len(slides)} slides")
    return result


def _build_slides_from_analysis(analysis, title=""):
    """
    Build video JSON directly from analysis insights when the video AI fails.
    Uses diverse scene types for a rich explainer video, not just charts.
    """
    slides = []
    video_title = title or analysis.get("title", "Data Analysis")
    metrics = analysis.get("key_metrics", [])
    insights = analysis.get("insights", [])
    chart_specs = analysis.get("chart_specs", [])
    comparisons = analysis.get("comparisons", [])
    recs = analysis.get("recommendations", [])

    # 1. Intro
    slides.append({
        "title": video_title,
        "scene": "intro",
        "voiceover": f"Welcome to this data analysis of {video_title}. "
                     f"Let's explore what the data tells us and uncover actionable insights.",
        "content": {
            "subtitle": video_title,
            "description": "Data Analysis Report"
        }
    })

    # 2. Context — explain what the data is about
    if analysis.get("summary"):
        slides.append({
            "title": "About This Data",
            "scene": "definition_card",
            "voiceover": analysis["summary"][:500],
            "content": {
                "term": video_title,
                "definition": analysis["summary"][:200],
                "category": "Data Analysis"
            }
        })

    # 3. Big picture — key metrics
    if metrics:
        stats = [{"number": m.get("value", ""), "label": m.get("label", "")} for m in metrics[:4]]
        slides.append({
            "title": "Key Metrics at a Glance",
            "scene": "stats_highlight",
            "voiceover": "Here are the headline numbers. " + " ".join(
                f"{m['label']} stands at {m['value']} — {m.get('context', '')}." for m in metrics[:3]
            ),
            "content": {
                "title": "Key Metrics",
                "stats": stats
            }
        })

    # 4. Data charts with explanation slides after each
    for i, spec in enumerate(chart_specs[:3]):
        # The chart itself
        slides.append({
            "title": spec.get("title", "Chart"),
            "scene": "data_chart",
            "voiceover": spec.get("description", f"Let's examine {spec.get('title', 'this chart')} in detail."),
            "content": {
                "chart_title": spec.get("title", "Chart"),
                "chart_type": spec.get("chart_type", "bar"),
                "x_column": spec.get("x_column", ""),
                "y_column": spec.get("y_column", ""),
                "y_columns": spec.get("y_columns", []),
                "insights": [ins.get("finding", "") for ins in insights[:3]]
            }
        })

        # Follow up with an explanation slide
        if insights and i < len(insights):
            ins = insights[i]
            slides.append({
                "title": ins.get("title", "Insight"),
                "scene": "definition_card",
                "voiceover": f"{ins.get('finding', '')} {ins.get('significance', '')}",
                "content": {
                    "term": ins.get("title", "Finding"),
                    "definition": ins.get("finding", ""),
                    "example": ins.get("significance", "")
                }
            })

    # 5. Comparisons — use before_after or comparison
    for comp in comparisons[:2]:
        items = comp.get("items", [])
        rows = [item.split(": ", 1) if ": " in item else [item, ""] for item in items]
        slides.append({
            "title": comp.get("title", "Comparison"),
            "scene": "comparison",
            "voiceover": f"Comparing {comp.get('title', '')}. {comp.get('winner', '')}",
            "content": {
                "headers": ["Item", "Value"],
                "rows": rows
            }
        })

    # 6. Relationships — mindmap if we have multiple metrics
    if len(metrics) >= 3:
        branches = []
        for m in metrics[:4]:
            branches.append({
                "name": m.get("label", ""),
                "subs": [m.get("value", ""), m.get("context", "")]
            })
        slides.append({
            "title": "How Metrics Connect",
            "scene": "mindmap_2level",
            "voiceover": "Let's see how these metrics relate to each other. " + " ".join(
                f"{m['label']} ({m['value']}) connects to the overall picture." for m in metrics[:3]
            ),
            "content": {
                "root": video_title,
                "branches": branches
            }
        })

    # 7. Key findings
    if insights:
        slides.append({
            "title": "Key Findings",
            "scene": "key_takeaways",
            "voiceover": "Here are the most important takeaways. " + " ".join(
                f"{i['finding']}." for i in insights[:3]
            ),
            "content": {
                "title": "Key Findings",
                "takeaways": [f"{i['title']}: {i['finding']}" for i in insights[:6]]
            }
        })

    # 8. Recommendations
    if recs:
        slides.append({
            "title": "Recommended Actions",
            "scene": "checklist",
            "voiceover": "Based on our analysis, here's what we recommend. " + " ".join(
                f"{r}" for r in recs[:3]
            ),
            "content": {
                "title": "Next Steps",
                "steps": recs[:6]
            }
        })

    # 9. Expert insight / impact
    if insights:
        top_insight = insights[0]
        slides.append({
            "title": "Bottom Line",
            "scene": "quote_callout",
            "voiceover": f"The most important takeaway: {top_insight.get('finding', '')} "
                         f"This means {top_insight.get('significance', 'we should act on this insight')}.",
            "content": {
                "quote": top_insight.get("finding", "The data tells a clear story."),
                "author": "Data Analysis",
                "source": video_title
            }
        })

    # 10. Summary
    slides.append({
        "title": "Summary",
        "scene": "bullet",
        "voiceover": f"That wraps up our analysis of {video_title}. " + (
            analysis.get("summary", "")[:300] if analysis.get("summary") else
            f"We examined {len(metrics)} key metrics, identified {len(insights)} insights, "
            f"and generated {len(chart_specs)} visualizations."
        ),
        "content": {
            "bullets": [
                f"Analyzed {len(metrics)} key metrics across the dataset",
                f"Identified {len(insights)} data-driven insights",
                f"Generated {len(chart_specs)} charts and visualizations",
                f"Proposed {len(recs)} actionable recommendations"
            ]
        }
    })

    return {
        "title": video_title,
        "author": "Analytivid",
        "title_voiceover": video_title,
        "slides": slides
    }
