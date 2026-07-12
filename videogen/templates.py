import asyncio
import edge_tts
import time
import os
import requests
from textwrap import wrap
from moviepy import TextClip, CompositeVideoClip, ColorClip, AudioFileClip, concatenate_videoclips, ImageClip, VideoFileClip
from concurrent.futures import ProcessPoolExecutor
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

# --- CONFIG ---
MAC_CODEC = "h264_videotoolbox"  # Hardware acceleration for Mac

# --- SAFE FONTS LIST (Available on most systems) ---
SAFE_FONTS = [
    "Arial",           # Most common, usually available
    "Helvetica",       # Mac default
    "Times-Roman",     # Usually available
    "Courier",         # Monospace, always available
    "DejaVu-Sans",     # Linux default, often on Mac
    "Verdana",         # Common on Windows/Mac
    "Georgia",         # Common serif font
]

# Try to find an available font
def get_safe_font():
    """Returns the first available font from the safe fonts list."""
    import sys
    if sys.platform == "darwin":  # macOS
        # macOS usually has these
        return "Helvetica"
    elif sys.platform == "win32":  # Windows
        return "Arial"
    else:  # Linux
        return "DejaVu-Sans"

SAFE_FONT = get_safe_font()

# --- DATA ---
slides_content = [
    {"type": "text_only", "title": "Abstract", 
     "text": "This study analyzes the stability of mRNA vaccines under varying thermal conditions."},
    {"type": "image_and_text", "title": "mRNA Vaccine", 
     "text": "Modern mRNA vaccines use lipid nanoparticles to deliver genetic instructions to cells.",
     "image_keywords": "mRNA vaccine"},
    {"type": "bullet_points", "title": "Key Findings",
     "bullets": ["Temperature sensitivity varies by formulation", "Cold chain logistics are critical",
                 "Degradation rates accelerate above 8°C", "Protein structure remains stable at 4°C"]},
    {"type": "formula_and_symbols", "title": "Einstein's Equation",
     "text": "The mass-energy equivalence is fundamental to modern physics.",
     "formula": r"$E = mc^2$"},
    {"type": "comparison", "title": "Storage Temperature Comparison",
     "left_label": "Standard (4°C)", "left_text": "98% stability over 6 months\nOptimal for long-term storage",
     "right_label": "Room Temp (25°C)", "right_text": "15% degradation in 48 hours\nRequires immediate use"},
    {"type": "two_images", "title": "DNA vs RNA Structure",
     "left_image": "DNA structure", "right_image": "RNA structure",
     "caption": "Comparing the structural differences between DNA and RNA molecules"},
    {"type": "text_and_subtopic", "title": "Methodology", "subtopic": "High-Performance Liquid Chromatography",
     "text": "Researchers employed HPLC to measure degradation rates with precision measurements every 24 hours."},
    {"type": "text_only", "title": "Conclusion",
     "text": "Strict cold-chain logistics remain the primary requirement for maintaining vaccine efficacy."}
]

# --- UTILITIES ---

def get_audio_text(slide):
    """Extracts appropriate text for audio based on slide type."""
    if slide['type'] == 'bullet_points':
        return slide['title'] + ". " + ". ".join(slide['bullets'])
    elif slide['type'] == 'comparison':
        return f"{slide['title']}. {slide['left_label']}: {slide['left_text']}. {slide['right_label']}: {slide['right_text']}"
    elif slide['type'] == 'two_images':
        return slide['title'] + ". " + slide.get('caption', '')
    elif slide['type'] == 'text_and_subtopic':
        return slide['title'] + ". " + slide['subtopic'] + ". " + slide['text']
    else:
        return slide.get('text', slide['title'])

async def generate_audio(text, filename):
    """Generates audio for a single slide."""
    communicate = edge_tts.Communicate(text, "en-US-AndrewNeural")
    await communicate.save(filename)
    return filename

async def create_all_audio(slides):
    """Generates all audio files in parallel."""
    tasks = [generate_audio(get_audio_text(slide), f"audio_{i}.mp3") 
             for i, slide in enumerate(slides)]
    return await asyncio.gather(*tasks)

def search_wikipedia_image(keywords, filename):
    """Search Wikipedia for an image."""
    try:
        search_url = "https://en.wikipedia.org/w/api.php"
        headers = {'User-Agent': 'VideoGenerator/1.0'}
        search_params = {"action": "query", "format": "json", "list": "search",
                        "srsearch": keywords, "srlimit": 1, "origin": "*"}
        r = requests.get(search_url, params=search_params, headers=headers, timeout=15)
        r.raise_for_status()
        data = r.json()
        
        if not data.get('query', {}).get('search'):
            return None
        
        page_title = data['query']['search'][0]['title']
        img_params = {"action": "query", "format": "json", "titles": page_title,
                     "prop": "pageimages", "piprop": "original", "origin": "*"}
        img_r = requests.get(search_url, params=img_params, headers=headers, timeout=15)
        img_r.raise_for_status()
        img_data = img_r.json()
        
        pages = img_data.get('query', {}).get('pages', {})
        page = list(pages.values())[0]
        
        if 'original' not in page:
            return None
        
        image_url = page['original']['source']
        img_response = requests.get(image_url, headers=headers, timeout=20)
        img_response.raise_for_status()
        
        with open(filename, 'wb') as f:
            f.write(img_response.content)
        return filename
    except:
        return None

def render_latex_formula(formula_latex, filename):
    """Renders a LaTeX formula to an image file."""
    fig = plt.figure(figsize=(12, 2), facecolor='none')
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis('off')
    ax.text(0.5, 0.5, formula_latex, fontsize=50, color='white',
            ha='center', va='center', usetex=False)
    fig.savefig(filename, transparent=True, bbox_inches='tight', dpi=150)
    plt.close(fig)
    return filename

# --- TEXT WRAPPING HELPERS ---

def wrap_text_for_width(text, font_size, max_width_px):
    """
    Wraps text to fit within a maximum pixel width.
    Returns wrapped text and calculated height.
    """
    # Estimate characters per line (empirical formula)
    chars_per_line = int(max_width_px / (font_size * 0.6))
    
    # Wrap the text, preserving existing line breaks
    wrapped_lines = []
    for paragraph in text.split('\n'):
        if paragraph.strip():
            lines = wrap(paragraph, width=chars_per_line)
            wrapped_lines.extend(lines)
        else:
            wrapped_lines.append('')  # Keep empty lines
    
    # Calculate approximate height
    line_height = font_size * 1.3
    total_height = len(wrapped_lines) * line_height
    
    return '\n'.join(wrapped_lines), total_height

def center_horizontally(clip, total_width=1280):
    """Centers a clip horizontally."""
    clip_width, _ = clip.size
    x_position = (total_width - clip_width) // 2
    return x_position

def create_text_clip_simple(text, font_size, color, max_width_px=None, 
                           font=None, stroke_width=0, stroke_color='black'):
    """
    Creates a TextClip using NO method with safe font handling.
    """
    # Use safe font if none specified
    if font is None:
        font = SAFE_FONT
    
    # Wrap text if max_width is specified
    if max_width_px:
        wrapped_text, _ = wrap_text_for_width(text, font_size, max_width_px)
    else:
        wrapped_text = text
    
    try:
        # Create the clip with NO method parameter
        clip = TextClip(
            text=wrapped_text,
            font_size=font_size,
            color=color,
            font=font,
            stroke_width=stroke_width,
            stroke_color=stroke_color
        )
        return clip
    except Exception as e:
        # If font fails, try without specifying font (use default)
        print(f"⚠️  Font {font} failed, using default: {str(e)}")
        clip = TextClip(
            text=wrapped_text,
            font_size=font_size,
            color=color,
            stroke_width=stroke_width,
            stroke_color=stroke_color
            # Don't specify font - let MoviePy use default
        )
        return clip

# --- SIMPLE TEXT CREATION FUNCTIONS ---

def create_title_clip(text, font_size=56, color='yellow'):
    """Creates a title text clip."""
    return create_text_clip_simple(
        text=text,
        font_size=font_size,
        color=color,
        stroke_width=2,
        stroke_color='black'
    )

def create_body_clip(text, font_size=38, color='white', max_width=1000):
    """Creates a body text clip with wrapping."""
    return create_text_clip_simple(
        text=text,
        font_size=font_size,
        color=color,
        max_width_px=max_width
    )

def create_bullet_clip(text, font_size=34, color='white', max_width=900):
    """Creates a bullet point text clip."""
    return create_text_clip_simple(
        text=text,
        font_size=font_size,
        color=color,
        max_width_px=max_width
    )

# --- PARALLEL SCENE RENDERER (USING NO METHOD) ---

def render_single_scene(args):
    """Renders one scene completely using NO method for text."""
    slide, audio_file, index = args
    
    audio = AudioFileClip(audio_file)
    duration = audio.duration
    bg = ColorClip(size=(1280, 720), color=(20, 30, 50)).with_duration(duration)
    clips = [bg]
    
    scene_type = slide['type']
    
    # TEXT ONLY SCENE
    if scene_type == 'text_only':
        # Title - single line, centered
        title = create_title_clip(slide['title']).with_duration(duration)
        title_x = center_horizontally(title)
        title = title.with_position((title_x, 80))
        
        # Body text - wrapped to fit width
        body = create_body_clip(slide['text'], max_width=1000).with_duration(duration)
        body_x = center_horizontally(body)
        body = body.with_position((body_x, 220))
        
        clips.extend([title, body])
    
    # IMAGE AND TEXT SCENE
    elif scene_type == 'image_and_text':
        # Title - left aligned
        title = create_title_clip(slide['title'], font_size=46).with_duration(duration).with_position((50, 40))
        
        # Body text - left aligned, wrapped
        body = create_body_clip(slide['text'], font_size=32, max_width=500).with_duration(duration).with_position((50, 120))
        
        clips.extend([title, body])
        
        # Image
        img_file = f"temp_img_{index}.jpg"
        if search_wikipedia_image(slide['image_keywords'], img_file):
            img = ImageClip(img_file).resized(height=500).with_duration(duration).with_position((650, 110))
            clips.append(img)
    
    # BULLET POINTS SCENE
    elif scene_type == 'bullet_points':
        # Title - centered
        title = create_title_clip(slide['title']).with_duration(duration)
        title_x = center_horizontally(title)
        title = title.with_position((title_x, 60))
        clips.append(title)
        
        # Bullets - left aligned
        y_pos = 200
        for bullet in slide['bullets'][:5]:
            bullet_text = f"• {bullet}"
            bullet_clip = create_bullet_clip(bullet_text).with_duration(duration).with_position((140, y_pos))
            clips.append(bullet_clip)
            y_pos += 80
    
    # FORMULA AND SYMBOLS SCENE
    elif scene_type == 'formula_and_symbols':
        # Title - centered
        title = create_title_clip(slide['title']).with_duration(duration)
        title_x = center_horizontally(title)
        title = title.with_position((title_x, 60))
        
        # Description text
        desc = create_body_clip(slide['text'], font_size=38, max_width=900).with_duration(duration)
        desc_x = center_horizontally(desc)
        desc = desc.with_position((desc_x, 140))
        
        clips.extend([title, desc])
        
        # Formula image
        formula_file = f"temp_formula_{index}.png"
        render_latex_formula(slide['formula'], formula_file)
        formula = ImageClip(formula_file).with_duration(duration).with_position(('center', 250))
        clips.append(formula)
    
    # COMPARISON SCENE
    elif scene_type == 'comparison':
        # Title - centered
        title = create_title_clip(slide['title'], font_size=52).with_duration(duration)
        title_x = center_horizontally(title)
        title = title.with_position((title_x, 40))
        clips.append(title)
        
        # Left side content
        left_content = f"{slide['left_label']}\n\n{slide['left_text']}"
        left_clip = create_body_clip(left_content, font_size=30, max_width=480).with_duration(duration)
        left_clip = left_clip.with_position((100, 150))
        
        # Right side content
        right_content = f"{slide['right_label']}\n\n{slide['right_text']}"
        right_clip = create_body_clip(right_content, font_size=30, max_width=480).with_duration(duration)
        right_clip = right_clip.with_position((700, 150))
        
        # Divider line
        divider = ColorClip(size=(4, 500), color=(100, 100, 100)).with_duration(duration).with_position((638, 150))
        
        clips.extend([left_clip, divider, right_clip])
    
    # TWO IMAGES SCENE
    elif scene_type == 'two_images':
        # Title - centered
        title = create_title_clip(slide['title'], font_size=52).with_duration(duration)
        title_x = center_horizontally(title)
        title = title.with_position((title_x, 30))
        clips.append(title)
        
        # Left image
        left_file = f"temp_left_{index}.jpg"
        if search_wikipedia_image(slide['left_image'], left_file):
            left_img = ImageClip(left_file).resized(width=500).with_duration(duration).with_position((90, 120))
            clips.append(left_img)
        
        # Right image
        right_file = f"temp_right_{index}.jpg"
        if search_wikipedia_image(slide['right_image'], right_file):
            right_img = ImageClip(right_file).resized(width=500).with_duration(duration).with_position((690, 120))
            clips.append(right_img)
        
        # Caption (if exists)
        if 'caption' in slide:
            caption = create_body_clip(slide['caption'], font_size=26, max_width=1100).with_duration(duration)
            caption_x = center_horizontally(caption)
            caption = caption.with_position((caption_x, 620))
            clips.append(caption)
    
    # TEXT AND SUBTOPIC SCENE
    elif scene_type == 'text_and_subtopic':
        # Main title - centered
        title = create_title_clip(slide['title']).with_duration(duration)
        title_x = center_horizontally(title)
        title = title.with_position((title_x, 60))
        
        # Subtopic - centered and highlighted
        subtopic = create_title_clip(
            slide['subtopic'], 
            font_size=42, 
            color='#64B5F6'
        ).with_duration(duration)
        subtopic_x = center_horizontally(subtopic)
        subtopic = subtopic.with_position((subtopic_x, 140))
        
        # Body text - wrapped and centered
        body = create_body_clip(slide['text'], font_size=34, max_width=900).with_duration(duration)
        body_x = center_horizontally(body)
        body = body.with_position((body_x, 220))
        
        clips.extend([title, subtopic, body])
    
    # Create final composite
    final_clip = CompositeVideoClip(clips, size=(1280, 720)).with_audio(audio)
    output_file = f"scene_{index}.mp4"
    
    # Write video file
    final_clip.write_videofile(
        output_file,
        fps=24,
        codec=MAC_CODEC,
        audio_codec="aac",
        logger=None,
        preset='ultrafast',
        threads=4
    )
    
    # Cleanup temporary files
    temp_files = [
        f"temp_img_{index}.jpg",
        f"temp_formula_{index}.png",
        f"temp_left_{index}.jpg", 
        f"temp_right_{index}.jpg"
    ]
    
    for temp_file in temp_files:
        if os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except:
                pass
    
    return output_file

# --- MAIN PIPELINE ---

async def run_pipeline():
    start = time.time()
    
    # Step 1: Generate ALL audio in parallel (async)
    print("🔊 Generating audio in parallel...")
    audio_start = time.time()
    audio_files = await create_all_audio(slides_content)
    print(f"   ✓ Audio generated: {time.time() - audio_start:.2f}s")
    
    # Step 2: Render ALL scenes in parallel (multiprocessing)
    print("🎬 Rendering scenes in PARALLEL...")
    render_start = time.time()
    
    render_args = [(slides_content[i], audio_files[i], i) for i in range(len(slides_content))]
    
    with ProcessPoolExecutor(max_workers=min(os.cpu_count(), 4)) as executor:
        scene_files = list(executor.map(render_single_scene, render_args))
    
    print(f"   ✓ Scenes rendered: {time.time() - render_start:.2f}s")
    
    # Step 3: Stitch scenes together
    print("🧵 Stitching scenes...")
    stitch_start = time.time()
    
    video_clips = [VideoFileClip(f) for f in scene_files]
    final = concatenate_videoclips(video_clips, method="compose")
    
    final.write_videofile(
        "research_summary.mp4",
        fps=24,
        codec=MAC_CODEC,
        audio_codec="aac",
        preset='ultrafast'
    )
    
    print(f"   ✓ Stitched: {time.time() - stitch_start:.2f}s")
    
    # Step 4: Cleanup intermediate files
    print("🧹 Cleaning up temporary files...")
    for f in audio_files + scene_files:
        if os.path.exists(f):
            try:
                os.remove(f)
            except:
                pass
    
    total_time = time.time() - start
    print(f"\n✅ TOTAL TIME: {total_time:.2f}s ({total_time/60:.1f} minutes)")
    print(f"📹 Video saved as: research_summary.mp4")

if __name__ == "__main__":
    asyncio.run(run_pipeline())