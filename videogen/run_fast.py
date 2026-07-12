#!/usr/bin/env python3
"""
Fast video generation entry point.
Uses optimized pipeline for quicker turnaround.
"""
import json, sys, os, uuid, asyncio, tempfile, shutil, contextlib, subprocess, time
from pathlib import Path
from dotenv import load_dotenv

dotenv_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path)

# Use optimized generator
from optimized_generator import generate_video_optimized, OUTPUT_DIR, THUMBS_DIR

BASE_DIR = Path(__file__).parent
TEMP_DIR = str(BASE_DIR / "temp_video_assets")
TEMP_DIR_PATH = Path(TEMP_DIR)
TEMP_DIR_PATH.mkdir(parents=True, exist_ok=True)
os.environ["TEMP_DIR"] = TEMP_DIR


def build_slides_from_args(args):
    """Build slides from command args - same as run.py but faster."""
    slides = []
    title = args.get("title", "Untitled")
    style = args.get("style", "professional")

    if args.get("action") == "generate_onboarding_video":
        script = args.get("script", title)

        # Query RAG for context (fast)
        rag_context = ""
        try:
            from rag_system import query_rag
            rag_results = query_rag(script, n_results=2)  # Reduced from 3
            if rag_results and rag_results[0]["relevance"] > 0.5:
                contexts = [f"  - {r['source']}: {r['text'][:200]}" for r in rag_results if r["source"] != "error"]
                if contexts:
                    rag_context = "\n\nRELEVANT PROJECT CONTEXT:\n" + "\n".join(contexts)
        except Exception:
            pass

        prompt = f"Create a tutorial about: {script}. Title: {title}. Style: {style}. Include 10-15 slides with varied scene types and detailed voiceovers.{rag_context}"
        try:
            from simple_video_generator_ai import generate_json_with_ai
            result = generate_json_with_ai(prompt)
            if isinstance(result, list):
                slides = result
            elif isinstance(result, dict):
                slides = result.get("slides", [])
            elif isinstance(result, str):
                slides = json.loads(result) if result.strip().startswith("[") else []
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
        from data_video_generator import generate_data_analysis_video
        data_desc = args.get("data_description", "")
        chart_type = args.get("chart_type", "bar")
        highlights = args.get("highlights", "")
        try:
            result = generate_data_analysis_video(
                data_rows=[],
                title=title,
                description=f"{data_desc} {highlights}".strip()
            )
            return result.get("slides", [])
        except Exception:
            pass
        slides = [
            {"title": title, "scene": "intro", "voiceover": f"Data: {title}", "content": {"subtitle": f"Chart: {chart_type}"}},
            {"title": "Overview", "scene": "bullet", "voiceover": data_desc, "content": {"bullets": [f"Analysis using {chart_type}", data_desc]}},
        ]
    return slides


def _run_pipeline(args):
    """Optimized pipeline."""
    start = time.time()
    action = args.get("action")
    title = args.get("title", "Untitled")
    public_host = args.get("public_host", "http://40.121.34.142:3000")

    video_id = str(uuid.uuid4())
    output_filename = f"{video_id}.mp4"
    output_path = str(OUTPUT_DIR / output_filename)

    # Build slides
    slides = build_slides_from_args(args)
    
    # Validate
    valid_slides = []
    for s in slides:
        if not isinstance(s, dict):
            continue
        if "scene" not in s:
            s["scene"] = "bullet"
        if "title" not in s:
            s["title"] = title
        if "voiceover" not in s:
            s["voiceover"] = s.get("title", "")
        if "content" not in s or not isinstance(s.get("content"), dict):
            s["content"] = {}
        valid_slides.append(s)
    
    if not valid_slides:
        valid_slides = [{"title": title, "scene": "intro", "voiceover": title, "content": {"subtitle": title}}]

    # Write JSON
    data = {"title": title, "author": "Analytivid", "title_voiceover": title, "slides": valid_slides}
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, dir=TEMP_DIR)
    json.dump(data, tmp)
    tmp_path = tmp.name
    tmp.close()

    try:
        # Use optimized generator
        result = asyncio.run(generate_video_optimized(tmp_path, output_path))
        
        thumb_path = THUMBS_DIR / f"{video_id}.png"
        thumb_ok = extract_thumbnail_fast(output_path, str(thumb_path))

        elapsed = time.time() - start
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
            "generation_time": elapsed,
        }
    except Exception as e:
        return {"success": False, "error": str(e), "id": video_id, "title": title, "status": "failed"}
    finally:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass


def extract_thumbnail_fast(video_path, thumb_path):
    """Fast thumbnail extraction."""
    try:
        subprocess.run([
            "ffmpeg", "-y", "-i", video_path,
            "-vframes", "1", "-q:v", "5",
            thumb_path
        ], capture_output=True, timeout=15)
        return Path(thumb_path).exists()
    except Exception:
        return False


def run():
    raw = sys.stdin.read()
    args = json.loads(raw)
    result = None
    with contextlib.redirect_stdout(sys.stderr):
        result = _run_pipeline(args)
    print(json.dumps(result))


if __name__ == "__main__":
    run()
