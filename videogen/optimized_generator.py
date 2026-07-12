"""
Optimized Video Generator - Faster Pipeline
Key optimizations:
1. Single pdflatex run (skip references)
2. Aggressive pdflatex flags
3. Parallel audio + image processing
4. Skip unnecessary cleanup
"""
import json, sys, os, uuid, asyncio, tempfile, subprocess, time
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

from simple_video_generator import (
    generate_latex,
    generate_audio,
    convert_pdf_to_images,
    TEMP_DIR,
    VOICE
)
from parallel_scene_creator import create_video_with_custom_voiceovers_parallel

OUTPUT_DIR = Path(__file__).parent / "output"
THUMBS_DIR = Path(__file__).parent / "thumbnails"
OUTPUT_DIR.mkdir(exist_ok=True)
THUMBS_DIR.mkdir(exist_ok=True)


def compile_latex_fast(latex_content: str, output_name: str = "presentation") -> str:
    """Fast PDF compilation - single pass, aggressive optimization."""
    temp_dir = Path(TEMP_DIR)
    temp_dir.mkdir(parents=True, exist_ok=True)
    
    tex_file = temp_dir / f"{output_name}.tex"
    pdf_file = temp_dir / f"{output_name}.pdf"
    
    # Write LaTeX
    tex_file.write_text(latex_content, encoding='utf-8')
    
    # Optimized pdflatex flags:
    # -interaction=nonstopmode: don't stop on errors
    # -halt-on-error: exit on first error (faster fail)
    # -no-shell-escape: security + speed
    # -draftmode: faster (no PDF output) - but we need PDF, so skip
    # -fmt: use precompiled format if available
    # -jobname: explicit output name
    # -output-directory: where to put files
    
    cmd = [
        "pdflatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-no-shell-escape",
        "-jobname", output_name,
        "-output-directory", str(temp_dir),
        str(tex_file)
    ]
    
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=60  # 60 second timeout
    )
    
    if result.returncode != 0:
        # Check if PDF was still created (warnings are ok)
        if not pdf_file.exists():
            print(f"❌ PDF compilation failed", file=sys.stderr)
            print(f"   Error: {result.stdout[-500:] if result.stdout else 'no output'}", file=sys.stderr)
            return None
    
    return str(pdf_file) if pdf_file.exists() else None


def extract_thumbnail_fast(video_path: str, thumb_path: str) -> bool:
    """Extract thumbnail - single frame, fast."""
    try:
        subprocess.run([
            "ffmpeg", "-y", "-i", video_path,
            "-vframes", "1", "-q:v", "5",  # Lower quality = faster
            thumb_path
        ], capture_output=True, timeout=15)
        return Path(thumb_path).exists()
    except Exception:
        return False


async def generate_video_optimized(json_file: str, output_video: str) -> dict:
    """Optimized video generation pipeline."""
    start_time = time.time()
    
    # 1. Load JSON
    with open(json_file, 'r') as f:
        data = json.load(f)
    
    slides = data.get("slides", [])
    title = data.get("title", "Video")
    
    print(f"[opt] Generating: {title} ({len(slides)} slides)", file=sys.stderr)
    
    # 2. Generate LaTeX
    latex_content = generate_latex(data)
    print(f"[opt] LaTeX generated: {len(latex_content)} chars", file=sys.stderr)
    
    # 3. Compile PDF (single pass)
    pdf_path = compile_latex_fast(latex_content, "presentation")
    if not pdf_path:
        return {"success": False, "error": "PDF compilation failed"}
    
    print(f"[opt] PDF compiled: {pdf_path}", file=sys.stderr)
    
    # 4. Convert PDF to images
    images = convert_pdf_to_images(pdf_path, TEMP_DIR)
    print(f"[opt] PDF converted: {len(images)} images", file=sys.stderr)
    
    # 5. Extract voiceovers
    voiceovers = []
    title_voiceover = data.get("title_voiceover", "") or title
    voiceovers.append(title_voiceover)
    
    for slide in slides:
        voiceover = slide.get("voiceover", "") or slide.get("title", "")
        voiceovers.append(voiceover)
    
    # Pad/trim to match images
    if len(voiceovers) < len(images):
        voiceovers.extend([""] * (len(images) - len(voiceovers)))
    elif len(voiceovers) > len(images):
        voiceovers = voiceovers[:len(images)]
    
    # 6. Generate audio (parallel)
    audio_paths = await generate_audio(voiceovers)
    print(f"[opt] Audio generated: {len(audio_paths)} files", file=sys.stderr)
    
    # 7. Create video
    await create_video_with_custom_voiceovers_parallel(
        images, audio_paths, output_video, TEMP_DIR
    )
    
    # 8. Extract thumbnail
    video_id = Path(output_video).stem
    thumb_path = THUMBS_DIR / f"{video_id}.png"
    thumb_ok = extract_thumbnail_fast(output_video, str(thumb_path))
    
    # 9. Minimal cleanup (skip for speed)
    # Only remove large temp files, keep small ones
    temp_dir = Path(TEMP_DIR)
    for file in temp_dir.glob("*.pdf"):
        file.unlink(missing_ok=True)
    for file in temp_dir.glob("*.tex"):
        file.unlink(missing_ok=True)
    for file in temp_dir.glob("*.aux"):
        file.unlink(missing_ok=True)
    for file in temp_dir.glob("*.log"):
        file.unlink(missing_ok=True)
    
    elapsed = time.time() - start_time
    print(f"[opt] Complete: {elapsed:.1f}s", file=sys.stderr)
    
    return {
        "success": True,
        "video_path": output_video,
        "thumbnail": str(thumb_path) if thumb_ok else "",
        "time_seconds": elapsed
    }


async def generate_video_from_json(json_file: str, output_video: str = "output.mp4"):
    """Wrapper for compatibility with run.py."""
    result = await generate_video_optimized(json_file, output_video)
    if not result.get("success"):
        raise RuntimeError(result.get("error", "Video generation failed"))
    return result


# CLI entry point
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python optimized_generator.py <json_file> [output.mp4]")
        sys.exit(1)
    
    json_file = sys.argv[1]
    output = sys.argv[2] if len(sys.argv) > 2 else "output.mp4"
    
    asyncio.run(generate_video_from_json(json_file, output))
