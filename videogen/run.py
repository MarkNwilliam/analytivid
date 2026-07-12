#!/usr/bin/env python3
import json, sys, os, uuid, asyncio, tempfile, shutil, contextlib, subprocess
from pathlib import Path
from dotenv import load_dotenv
dotenv_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path)

from simple_video_generator import generate_video_from_json
from chart_generator import generate_chart_from_spec, CHART_DIR

BASE_DIR = Path(__file__).parent
TEMP_DIR = str(BASE_DIR / "temp_video_assets")
OUTPUT_DIR = BASE_DIR / "output"
THUMBS_DIR = BASE_DIR / "thumbnails"
TEMP_DIR_PATH = Path(TEMP_DIR)
TEMP_DIR_PATH.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
THUMBS_DIR.mkdir(parents=True, exist_ok=True)
os.environ["TEMP_DIR"] = TEMP_DIR


def build_slides_from_args(args):
    slides = []
    title = args.get("title", "Untitled")
    style = args.get("style", "professional")

    if args.get("action") == "generate_onboarding_video":
        script = args.get("script", title)

        # Query RAG for relevant context about this topic
        rag_context = ""
        try:
            from rag_system import query_rag
            rag_results = query_rag(script, n_results=3)
            if rag_results and rag_results[0]["relevance"] > 0.5:
                contexts = [f"  - {r['source']}: {r['text'][:300]}" for r in rag_results if r["source"] != "error"]
                if contexts:
                    rag_context = "\n\nRELEVANT PROJECT CONTEXT FROM KNOWLEDGE BASE:\n" + "\n".join(contexts)
                    rag_context += "\n\nUse this context to make the video specific to the project's actual files and documentation."
        except Exception as e:
            print(f"RAG query failed ({e}), continuing without context", file=sys.stderr)

        prompt = f"Create a comprehensive, in-depth tutorial about: {script}. Title: {title}. Style: {style}. Include at least 15-25 slides with varied scene types, detailed voiceovers (80-150 words each), and professional diagrams.{rag_context}"
        try:
            from simple_video_generator_ai import generate_json_with_ai
            result = generate_json_with_ai(prompt)
            # Handle case where AI returns a list directly instead of {"slides": [...]}
            if isinstance(result, list):
                slides = result
            elif isinstance(result, dict):
                slides = result.get("slides", [])
            elif isinstance(result, str):
                slides = json.loads(result) if result.strip().startswith("[") else []
            else:
                slides = []
            # Filter to only valid dict slides
            slides = [s for s in slides if isinstance(s, dict) and "scene" in s]
            if slides:
                return slides
        except Exception as e:
            print(f"AI generation failed ({e}), using template", file=sys.stderr)
        slides = [
            {"title": title, "scene": "intro", "voiceover": f"Welcome to {title}. {script}", "content": {"subtitle": style}},
            {"title": "Overview", "scene": "content_layout", "voiceover": script, "content": {"blocks": [{"type": "paragraph", "text": script}]}},
            {"title": "Summary", "scene": "bullet", "voiceover": f"This concludes {title}.", "content": {"bullets": ["You now have a solid foundation", "Practice and explore further", "Reach out with any questions"]}},
        ]
    elif args.get("action") == "generate_data_video":
        # Redirect to the new two-stage data analysis pipeline
        data_desc = args.get("data_description", "")
        chart_type = args.get("chart_type", "bar")
        highlights = args.get("highlights", "")
        try:
            from data_video_generator import generate_data_analysis_video
            # Build minimal data_rows from description if no actual data provided
            result = generate_data_analysis_video(
                data_rows=[],
                title=title,
                description=f"{data_desc} {highlights}".strip()
            )
            return result.get("slides", [])
        except Exception as e:
            print(f"Data video pipeline failed ({e}), using template", file=sys.stderr)
        slides = [
            {"title": title, "scene": "intro", "voiceover": f"Data presentation: {title}", "content": {"subtitle": f"Chart: {chart_type}"}},
            {"title": "Data Overview", "scene": "bullet", "voiceover": data_desc, "content": {"bullets": [f"Analysis using {chart_type} chart", data_desc]}},
            {"title": "Key Insights", "scene": "bullet", "voiceover": highlights or "Key insights", "content": {"bullets": [highlights or "Data-driven insights", "Visual representation attached"]}},
        ]
    return slides


def generate_chart_slides(data_rows, title):
    chart_slides = []
    try:
        from data_analyzer import analyze_data, analyze_data_fallback
        try:
            chart_slides = analyze_data(data_rows)
        except Exception as e:
            print(f"AI analysis failed ({e}), using fallback", file=sys.stderr)
            chart_slides = analyze_data_fallback(data_rows)
    except ImportError:
        from data_analyzer import analyze_data_fallback
        chart_slides = analyze_data_fallback(data_rows)
    if not chart_slides:
        chart_slides = analyze_data_fallback(data_rows)

    valid_slides = []
    for slide in chart_slides:
        scene = slide.get("scene", "")
        content = slide.get("content", {})

        # If it's not a data_chart scene (e.g. bullet summary), keep it as-is
        if scene != "data_chart":
            valid_slides.append(slide)
            continue

        chart_spec = {
            "type": content.get("chart_type", "bar"),
            "x_column": content.get("x_column"),
            "y_column": content.get("y_column"),
            "y_columns": content.get("y_columns", []),
            "title": content.get("chart_title", slide.get("title", "Chart")),
            "style": "professional",
        }
        chart_data = content.get("data", data_rows)
        if not chart_data:
            print(f"  No data for chart, skipping", file=sys.stderr)
            continue
        try:
            chart_path = generate_chart_from_spec(chart_spec, chart_data)
        except Exception as e:
            print(f"  Chart generation failed: {e}, skipping slide", file=sys.stderr)
            continue
        if not chart_path or not os.path.exists(chart_path):
            print(f"  Chart file not created, skipping", file=sys.stderr)
            continue
        dest = Path(TEMP_DIR) / Path(chart_path).name
        shutil.copy2(chart_path, dest)
        content["chart_image"] = Path(chart_path).name
        valid_slides.append(slide)

    return valid_slides


def extract_thumbnail(video_path, thumb_path):
    try:
        subprocess.run([
            "ffmpeg", "-y", "-i", video_path,
            "-vframes", "1", "-q:v", "5",  # Lower quality = faster
            str(thumb_path)
        ], capture_output=True, timeout=15)
        return thumb_path.exists()
    except Exception:
        return False


def _run_pipeline(args):
    action = args.get("action")
    title = args.get("title", "Untitled")
    public_host = args.get("public_host", "http://40.121.34.142:3000")
    start_time = __import__('time').time()

    video_id = str(uuid.uuid4())
    output_filename = f"{video_id}.mp4"
    output_path = str(OUTPUT_DIR / output_filename)

    slides = build_slides_from_args(args)

    # Validate slides: filter out non-dict entries, ensure required fields
    valid_slides = []
    for s in slides:
        if not isinstance(s, dict):
            print(f"  Skipping non-dict slide: {repr(s)[:80]}", file=sys.stderr)
            continue
        if "scene" not in s:
            s["scene"] = "bullet"
        if "title" not in s:
            s["title"] = title
        if "voiceover" not in s:
            s["voiceover"] = s.get("title", "")
        if "content" not in s:
            s["content"] = {}
        if not isinstance(s.get("content"), dict):
            s["content"] = {}
        valid_slides.append(s)
    slides = valid_slides

    if not slides:
        slides = [{"title": title, "scene": "intro", "voiceover": title, "content": {"subtitle": title}}]

    if action == "analyze_and_generate_video":
        data_rows = args.get("data_rows", [])
        description = args.get("data_description", "") or args.get("description", "")
        if data_rows:
            try:
                from data_video_generator import generate_data_analysis_video
                result = generate_data_analysis_video(
                    data_rows=data_rows,
                    title=title,
                    description=description
                )
                slides = result.get("slides", [])
            except Exception as e:
                print(f"Data video pipeline failed ({e}), falling back to legacy", file=sys.stderr)
                chart_slides = generate_chart_slides(data_rows, title)
                slides = [
                    {"title": title, "scene": "intro", "voiceover": f"Data analysis: {title}", "content": {"subtitle": "AI-Generated Analysis"}},
                    *chart_slides,
                    {"title": "Summary", "scene": "bullet", "voiceover": f"Analysis of {title} complete.", "content": {"bullets": ["Data analyzed by AI", "Charts generated automatically", "Insights extracted from patterns"]}},
                ]

    data = {"title": title, "author": "Analytivid", "title_voiceover": title, "slides": slides}
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, dir=TEMP_DIR)
    json.dump(data, tmp)
    tmp_path = tmp.name
    tmp.close()

    try:
        asyncio.run(generate_video_from_json(tmp_path, output_path))

        thumb_path = THUMBS_DIR / f"{video_id}.png"
        thumb_ok = extract_thumbnail(output_path, thumb_path)

        return {
            "success": True,
            "id": video_id,
            "title": title,
            "duration": args.get("duration", 60),
            "style": args.get("style", "professional"),
            "status": "rendered",
            "url": f"{public_host}/videos/{output_filename}",
            "thumbnail": f"{public_host}/thumbnails/{video_id}.png" if thumb_ok else "",
            "video_path": output_path,
        }
    except Exception as e:
        return {"success": False, "error": str(e), "id": video_id, "title": title, "status": "failed"}
    finally:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass


def run():
    raw = sys.stdin.read()
    args = json.loads(raw)
    result = None
    with contextlib.redirect_stdout(sys.stderr):
        result = _run_pipeline(args)
    print(json.dumps(result))


if __name__ == "__main__":
    run()
