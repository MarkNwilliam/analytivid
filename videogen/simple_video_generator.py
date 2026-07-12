#!/usr/bin/env python3
"""
SIMPLE VIDEO GENERATOR
Clean implementation with 7 core scene types:
1. Introduction
2. Image Explainer
3. Bullet Points
4. Comparison (Table)
5. Formula Explainer
6. Simple Flowchart
7. Math Scene Explainer
"""

import json
import os
import subprocess
import asyncio
import time
from pathlib import Path
from typing import List, Dict
import edge_tts

# Import only the image conversion and video assembly functions
from parallel_pdf_converter import convert_pdf_to_images_optimized as convert_pdf_to_images
from parallel_scene_creator import create_video_with_custom_voiceovers_parallel

# Import ALL scene generators from the scenes package (60+ types)
from scenes import (
    generate_intro,
    generate_image_explainer,
    generate_bullets,
    generate_comparison,
    generate_formula,
    generate_flowchart,
    generate_math,
    generate_2level_mindmap,
    generate_chemistry_reaction,
    generate_circular_diagram,
    generate_code_annotation,
    generate_decision_tree,
    generate_data_flow,
    generate_consort_flowchart,
    generate_dfd_diagram,
    generate_directory_structure,
    generate_doa_diagram,
    generate_financial_markets,
    generate_tikz_flowchart,
    generate_protocol_flowchart,
    generate_full_mindmap,
    generate_selection_flowchart,
    generate_matrix_graph,
    generate_network_diagram,
    generate_navigation_diagram,
    generate_venn_diagram,
    generate_porter_model,
    generate_process_flow,
    generate_scenario_tree,
    generate_constellation,
    generate_priority_diagram,
    generate_horizontal_flow,
    generate_circular_smart,
    generate_abstraction_levels,
    generate_pera_diagram,
    generate_supply_chain_marketing,
    generate_system_combination,
    generate_bar_chart_horizontal,
    generate_image_under_text,
    generate_image_bullets,
    generate_dual_image_rows,
    generate_dual_image_cols,
    generate_labeled_diagram,
    generate_process_gallery,
    generate_growth_curve,
    generate_data_chart,
    generate_labeled_diagram_ai,
    generate_formula_breakdown,
    generate_math_problem,
    generate_intercept_flow,
    generate_sequence_timeline,
    generate_fishbone,
    generate_timeline_horizontal,
    generate_layered_stack,
    generate_state_machine,
    generate_hierarchy_tree,
    generate_chemistry_explainer,
    generate_triangular_triad,
    generate_code_explainer,
    generate_concept_formula,
    generate_range_chart,
    generate_content_layout,
    generate_quiz,
    generate_key_takeaways,
    generate_definition_card,
    generate_stats_highlight,
    generate_checklist,
    generate_quote_callout,
    generate_before_after,
    generate_code_output,
    generate_architecture_diagram,
    generate_gantt_chart
)

# Import image fetching logic
from image_scenes_v2 import get_wikimedia_images_parallel

# ========== CONFIGURATION ==========
TEMP_DIR = "temp_video_assets"
VOICE = "en-US-GuyNeural"
OUTPUT_DIR = Path.cwd()

# ========== LATEX GENERATION ==========

def generate_latex(data: Dict) -> str:
    """Generate complete LaTeX document from JSON data."""
    
    _today = r"\today"
    latex = [
        r"\documentclass[11pt,aspectratio=169]{beamer}",
        r"\usepackage[utf8]{inputenc}",
        r"\usepackage[T1]{fontenc}",
        r"\usepackage{amsmath, amssymb, bm}",
        r"\usepackage{times}",
        r"\usepackage{pgfplots}",
        r"\pgfplotsset{compat=1.18}",
        r"\newcommand{\mx}[1]{\mathbf{\bm{#1}}}",
        r"\newcommand{\vc}[1]{\mathbf{\bm{#1}}}",
        r"\usepackage{graphicx}",
        r"\usepackage{listings}",
        r"\usepackage{xcolor}",
        r"\usepackage{booktabs}",
        r"\usepackage{tikz}",
        r"\usepackage{caption}",
        r"\usepackage{array}",
        r"\usepackage{adjustbox}",
        r"\usepackage{smartdiagram}",
        r"\usepackage{tikz-cd}",
        r"\usepackage[most]{tcolorbox}",
        r"\usepackage[version=3,arrows=pgf]{mhchem}",
        r"\usepackage{inconsolata}",
        r"\usetikzlibrary{shapes, arrows, positioning, calc, shadows, shadows.blur, trees, mindmap, matrix, automata, quotes, chains, decorations.pathmorphing, decorations.pathreplacing, backgrounds, fit, shapes.symbols, shapes.multipart, arrows.meta, graphs, patterns}",
        r"\pgfdeclarelayer{background}",
        r"\pgfdeclarelayer{foreground}",
        r"\pgfsetlayers{background,main,foreground}",
        "",
        r"% Custom PGF Shape: Datastore for DFD",
        r"\makeatletter",
        r"\pgfdeclareshape{datastore}{",
        r"  \inheritsavedanchors[from=rectangle]",
        r"  \inheritanchorborder[from=rectangle]",
        r"  \inheritanchor[from=rectangle]{center}",
        r"  \inheritanchor[from=rectangle]{base}",
        r"  \inheritanchor[from=rectangle]{north}",
        r"  \inheritanchor[from=rectangle]{north east}",
        r"  \inheritanchor[from=rectangle]{east}",
        r"  \inheritanchor[from=rectangle]{south east}",
        r"  \inheritanchor[from=rectangle]{south}",
        r"  \inheritanchor[from=rectangle]{south west}",
        r"  \inheritanchor[from=rectangle]{west}",
        r"  \inheritanchor[from=rectangle]{north west}",
        r"  \backgroundpath{",
        r"    \southwest \pgf@xa=\pgf@x \pgf@ya=\pgf@y",
        r"    \northeast \pgf@xb=\pgf@x \pgf@yb=\pgf@y",
        r"    \pgfpathmoveto{\pgfpoint{\pgf@xa}{\pgf@ya}}",
        r"    \pgfpathlineto{\pgfpoint{\pgf@xb}{\pgf@ya}}",
        r"    \pgfpathmoveto{\pgfpoint{\pgf@xa}{\pgf@yb}}",
        r"    \pgfpathlineto{\pgfpoint{\pgf@xb}{\pgf@yb}}",
        r" }",
        r"}",
        r"\makeatother",
        "",
        r"% Chemistry definitions",
        r"\newcommand\ncoord[2][0,0]{%",
        r"    \tikz[remember picture,overlay]{\path (#1) coordinate (#2);}%",
        r"}",
        r"\newcommand\ccoord[1]{\ncoord[0.5em,0.9em]{#1}}%",
        r"\newcommand\bcoord[1]{\ncoord[0.4em,-0.3em]{#1}}%",
        r"\newcommand\dcoord[1]{\ncoord[0.9em,1.5em]{#1}}%",
        r"\newcommand\ecoord[1]{\ncoord[0.9em,-0.3em]{#1}}%",
        r"\tikzset{",
        r"    oxidation/.style={thick,red!80!black},",
        r"    reduction/.style={thick,blue!80!black},",
        r"}",
        "",
        r"% Theme and colors",
        r"\usetheme{Madrid}",
        r"\usecolortheme{dolphin}",
        r"\definecolor{primary}{RGB}{41, 128, 185}",
        r"\definecolor{accent}{RGB}{231, 76, 60}",
        r"\definecolor{lightgray}{RGB}{245, 245, 245}",
        r"\definecolor{secondary}{RGB}{39, 174, 96}",
        "",
    ]

    # Import design system colors so scenes using get_color_at() work
    try:
        from scenes.design_system import get_tikz_color_defs
        latex.extend(get_tikz_color_defs())
    except ImportError:
        pass

    latex.extend([
        f"\\title{{{data.get('title', 'Presentation')}}}",
        f"\\author{{{data.get('author', '')}}}",
        f"\\date{{{data.get('date', _today)}}}",
        "",
        r"\begin{document}",
        "",
        r"\begin{frame}",
        r"\titlepage",
        r"\end{frame}",
        ""
    ])
    
    # Process each slide
    for slide in data.get("slides", []):
        latex.extend(generate_slide(slide))
    
    latex.append(r"\end{document}")
    
    return "\n".join(latex)


def generate_slide(slide: Dict) -> List[str]:
    """Generate LaTeX for a single slide based on scene type."""
    
    scene_type = slide.get("scene", "bullet")
    content = []
    
    content.append(r"\begin{frame}[fragile]")
    content.append(f"\\frametitle{{{slide.get('title', '')}}}")
    
    # Route to appropriate scene generator
    if scene_type == "intro":
        content.extend(generate_intro(slide))
    elif scene_type == "image_explainer":
        content.extend(generate_image_explainer(slide))
    elif scene_type == "bullet":
        content.extend(generate_bullets(slide))
    elif scene_type == "comparison":
        content.extend(generate_comparison(slide))
    elif scene_type == "formula":
        content.extend(generate_formula(slide))
    elif scene_type == "flowchart":
        content.extend(generate_flowchart(slide))
    elif scene_type == "math":
        content.extend(generate_math(slide))
    elif scene_type == "mindmap_2level":
        content.extend(generate_2level_mindmap(slide))
    elif scene_type == "chemistry_reaction":
        content.extend(generate_chemistry_reaction(slide))
    elif scene_type == "circular":
        content.extend(generate_circular_diagram(slide))
    elif scene_type == "code_annotation":
        content.extend(generate_code_annotation(slide))
    elif scene_type == "decision_tree":
        content.extend(generate_decision_tree(slide))
    elif scene_type == "data_flow":
        content.extend(generate_data_flow(slide))
    elif scene_type == "consort_flowchart":
        content.extend(generate_consort_flowchart(slide))
    elif scene_type == "dfd_diagram":
        content.extend(generate_dfd_diagram(slide))
    elif scene_type == "directory_structure":
        content.extend(generate_directory_structure(slide))
    elif scene_type == "doa_diagram":
        content.extend(generate_doa_diagram(slide))
    elif scene_type == "financial_markets":
        content.extend(generate_financial_markets(slide))
    elif scene_type == "tikz_flowchart":
        content.extend(generate_tikz_flowchart(slide))
    elif scene_type == "protocol_flowchart":
        content.extend(generate_protocol_flowchart(slide))
    elif scene_type == "full_mindmap":
        content.extend(generate_full_mindmap(slide))
    elif scene_type == "selection_flowchart":
        content.extend(generate_selection_flowchart(slide))
    elif scene_type == "matrix_graph":
        content.extend(generate_matrix_graph(slide))
    elif scene_type == "network_diagram":
        content.extend(generate_network_diagram(slide))
    elif scene_type == "navigation_diagram":
        content.extend(generate_navigation_diagram(slide))
    elif scene_type == "venn_diagram":
        content.extend(generate_venn_diagram(slide))
    elif scene_type == "porter_model":
        content.extend(generate_porter_model(slide))
    elif scene_type == "process_flow":
        content.extend(generate_process_flow(slide))
    elif scene_type == "scenario_tree":
        content.extend(generate_scenario_tree(slide))
    elif scene_type == "constellation":
        content.extend(generate_constellation(slide))
    elif scene_type == "priority_diagram":
        content.extend(generate_priority_diagram(slide))
    elif scene_type == "horizontal_flow":
        content.extend(generate_horizontal_flow(slide))
    elif scene_type == "circular_smart":
        content.extend(generate_circular_smart(slide))
    elif scene_type == "abstraction_levels":
        content.extend(generate_abstraction_levels(slide))
    elif scene_type == "pera_diagram":
        content.extend(generate_pera_diagram(slide))
    elif scene_type == "supply_chain_marketing":
        content.extend(generate_supply_chain_marketing(slide))
    elif scene_type == "system_combination":
        content.extend(generate_system_combination(slide))
    elif scene_type == "bar_chart_horizontal":
        content.extend(generate_bar_chart_horizontal(slide))
    elif scene_type == "image_under_text":
        content.extend(generate_image_under_text(slide))
    elif scene_type == "image_bullets":
        content.extend(generate_image_bullets(slide))
    elif scene_type == "dual_image_rows":
        content.extend(generate_dual_image_rows(slide))
    elif scene_type == "dual_image_cols":
        content.extend(generate_dual_image_cols(slide))
    elif scene_type == "labeled_diagram":
        content.extend(generate_labeled_diagram(slide))
    elif scene_type == "process_gallery":
        content.extend(generate_process_gallery(slide))
    elif scene_type == "growth_curve":
        content.extend(generate_growth_curve(slide))
    elif scene_type == "data_chart":
        content.extend(generate_data_chart(slide))
    elif scene_type == "labeled_diagram_ai":
        content.extend(generate_labeled_diagram_ai(slide))
    elif scene_type == "formula_breakdown":
        content.extend(generate_formula_breakdown(slide))
    elif scene_type == "math_problem":
        content.extend(generate_math_problem(slide))
    elif scene_type == "intercept_flow":
        content.extend(generate_intercept_flow(slide))
    elif scene_type == "sequence_timeline":
        content.extend(generate_sequence_timeline(slide))
    elif scene_type == "fishbone":
        content.extend(generate_fishbone(slide))
    elif scene_type == "timeline_horizontal":
        content.extend(generate_timeline_horizontal(slide))
    elif scene_type == "layered_stack":
        content.extend(generate_layered_stack(slide))
    elif scene_type == "state_machine":
        content.extend(generate_state_machine(slide))
    elif scene_type == "hierarchy_tree":
        content.extend(generate_hierarchy_tree(slide))
    elif scene_type == "chemistry_explainer":
        content.extend(generate_chemistry_explainer(slide))
    elif scene_type == "triangular_triad":
        content.extend(generate_triangular_triad(slide))
    elif scene_type == "code_explainer":
        content.extend(generate_code_explainer(slide))
    elif scene_type == "concept_formula":
        content.extend(generate_concept_formula(slide))
    elif scene_type == "range_chart":
        content.extend(generate_range_chart(slide))
    elif scene_type == "content_layout":
        content.extend(generate_content_layout(slide))
    elif scene_type == "quiz":
        content.extend(generate_quiz(slide))
    elif scene_type == "key_takeaways":
        content.extend(generate_key_takeaways(slide))
    elif scene_type == "definition_card":
        content.extend(generate_definition_card(slide))
    elif scene_type == "stats_highlight":
        content.extend(generate_stats_highlight(slide))
    elif scene_type == "checklist":
        content.extend(generate_checklist(slide))
    elif scene_type == "quote_callout":
        content.extend(generate_quote_callout(slide))
    elif scene_type == "before_after":
        content.extend(generate_before_after(slide))
    elif scene_type == "code_output":
        content.extend(generate_code_output(slide))
    elif scene_type == "architecture_diagram":
        content.extend(generate_architecture_diagram(slide))
    elif scene_type == "gantt_chart":
        content.extend(generate_gantt_chart(slide))
    else:
        content.extend(generate_bullets(slide))  # Default to bullets
    
    content.append(r"\end{frame}")
    content.append("")
    
    return content


# ========== PDF COMPILATION ==========

def compile_latex_to_pdf(latex_content: str, output_name: str = "presentation") -> str:
    """Compile LaTeX to PDF."""
    
    temp_dir = Path(TEMP_DIR)
    temp_dir.mkdir(exist_ok=True)
    
    tex_file = temp_dir / f"{output_name}.tex"
    pdf_file = temp_dir / f"{output_name}.pdf"
    
    # Write LaTeX file
    with open(tex_file, 'w', encoding='utf-8') as f:
        f.write(latex_content)
    
    print(f"✓ Created: {tex_file}")
    
    # Compile to PDF
    print(f"📝 Compiling PDF...")
    
    # OPTIMIZATION: Single pass compilation with aggressive flags
    # Skip second run for speed (we don't use cross-references)
    cmd = [
        "pdflatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-no-shell-escape",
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
        if not pdf_file.exists():
            print(f"❌ PDF compilation failed", file=sys.stderr)
            return None
    
    if pdf_file.exists():
        print(f"✓ PDF created: {pdf_file}")
        
        # Clean up auxiliary files
        for ext in ['.aux', '.log', '.nav', '.out', '.snm', '.toc', '.vrb']:
            aux_file = temp_dir / f"{output_name}{ext}"
            if aux_file.exists():
                aux_file.unlink()
        
        return str(pdf_file)
    
    return None


# ========== AUDIO GENERATION ==========

async def generate_audio(voiceovers: List[str]) -> List[str]:
    """Generate audio files for all voiceovers in parallel."""
    
    temp_dir = Path(TEMP_DIR)
    temp_dir.mkdir(exist_ok=True)
    
    print(f"\n🎤 Generating {len(voiceovers)} audio files...")
    
    tasks = [
        generate_single_audio(text, i, temp_dir)
        for i, text in enumerate(voiceovers, 1)
    ]
    
    audio_paths = await asyncio.gather(*tasks)
    
    print(f"✓ All audio files generated\n")
    
    return audio_paths


async def generate_single_audio(text: str, slide_num: int, temp_dir: Path) -> str:
    """Generate a single audio file."""
    
    output_path = temp_dir / f"audio_{slide_num}.mp3"
    
    if not text or text.strip() == "":
        # Create silent audio
        cmd = [
            'ffmpeg', '-y', '-loglevel', 'error',
            '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
            '-t', '2', '-c:a', 'libmp3lame', '-b:a', '128k', str(output_path)
        ]
        process = await asyncio.create_subprocess_exec(*cmd)
        await process.communicate()
        print(f"  ✓ Slide {slide_num}: Silent audio")
    else:
        # Generate TTS
        try:
            communicate = edge_tts.Communicate(text, VOICE)
            await communicate.save(str(output_path))
            print(f"  ✓ Slide {slide_num}: TTS generated ({len(text)} chars)")
        except Exception as e:
            print(f"  ⚠️  Slide {slide_num}: TTS failed, using silent audio")
            # Fallback to silent
            cmd = [
                'ffmpeg', '-y', '-loglevel', 'error',
                '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
                '-t', '2', '-c:a', 'libmp3lame', '-b:a', '128k', str(output_path)
            ]
            process = await asyncio.create_subprocess_exec(*cmd)
            await process.communicate()
    
    return str(output_path)


# ========== VIDEO ASSEMBLY ==========

# Import the proven video assembly function
from parallel_scene_creator import create_video_with_custom_voiceovers_parallel



# ========== MAIN FUNCTION ==========

async def generate_video_from_json(json_file: str, output_video: str = "output.mp4"):
    """Main function to generate video from JSON."""
    
    start_time = time.time()
    
    print(f"\n{'='*70}")
    print(f"SIMPLE VIDEO GENERATOR")
    print(f"{'='*70}\n")
    
    # 1. Load JSON
    print("1️⃣  Loading JSON...")
    with open(json_file, 'r') as f:
        data = json.load(f)
    print(f"  ✓ Loaded: {json_file}")
    
    # 1.5 Pre-download images if keyword exists
    print("\n1.5️⃣  Processing automated images...")
    keywords = set()
    image_scenes = [
        "image_under_text", "image_bullets", "dual_image_rows", 
        "dual_image_cols", "image_explainer", "labeled_diagram",
        "process_gallery"
    ]
    
    for slide in data.get("slides", []):
        if slide.get("scene") in image_scenes:
            content = slide.get("content", {})
            # Check for generic image_keyword
            kw = content.get("image_keyword")
            if kw: keywords.add(kw)
            
            # Check for multiple keywords (e.g. image_keyword1, image_keyword2, up to 4)
            for i in range(1, 5):
                kw_i = content.get(f"image_keyword{i}")
                if kw_i: keywords.add(kw_i)
    
    if keywords:
        image_map = get_wikimedia_images_parallel(list(keywords))
        for slide in data.get("slides", []):
            if slide.get("scene") in image_scenes:
                content = slide.get("content", {})
                
                # Map single keyword
                kw = content.get("image_keyword")
                if kw and image_map.get(kw):
                    content["image"] = image_map[kw]
                
                # Map multiple keywords
                for i in range(1, 5):
                    kw_i = content.get(f"image_keyword{i}")
                    if kw_i and image_map.get(kw_i):
                        content[f"image{i}"] = image_map[kw_i]
    else:
        print("  ℹ️  No automated images requested")
    
    # 2. Generate LaTeX
    print("\n2️⃣  Generating LaTeX...")
    latex_content = generate_latex(data)
    
    # 3. Compile to PDF
    print("\n3️⃣  Compiling PDF...")
    pdf_path = compile_latex_to_pdf(latex_content, "presentation")
    
    if not pdf_path:
        print("❌ Failed to create PDF")
        return
    
    # 4. Convert PDF to images
    print("\n4️⃣  Converting PDF to images...")
    images = convert_pdf_to_images(pdf_path, TEMP_DIR)
    print(f"  ✓ Created {len(images)} images")
    
    # 5. Extract voiceovers - MUST match number of PDF pages!
    # First voiceover is for the title page
    voiceovers = []
    
    # Title page voiceover (use title or create silent)
    title_voiceover = data.get("title_voiceover", "") or data.get("title", "")
    voiceovers.append(title_voiceover)
    
    # Slide voiceovers (use voiceover or title as fallback)
    for slide in data.get("slides", []):
        voiceover = slide.get("voiceover", "")
        if not voiceover:
            # Fallback to reading the slide title
            voiceover = slide.get("title", "")
        voiceovers.append(voiceover)
    
    print(f"\n  ℹ️  Total scenes: {len(images)}")
    print(f"  ℹ️  Total voiceovers: {len(voiceovers)}")
    
    # Ensure voiceovers match images
    if len(voiceovers) < len(images):
        # Pad with empty voiceovers
        voiceovers.extend([""] * (len(images) - len(voiceovers)))
        print(f"  ⚠️  Padded {len(images) - len(voiceovers)} empty voiceovers")
    elif len(voiceovers) > len(images):
        # Trim extra voiceovers
        voiceovers = voiceovers[:len(images)]
        print(f"  ⚠️  Trimmed {len(voiceovers) - len(images)} extra voiceovers")
    
    # 6. Generate audio
    print("\n5️⃣  Generating audio...")
    audio_paths = await generate_audio(voiceovers)
    
    # 7. Create video using proven parallel method
    print("\n6️⃣  Assembling video...")
    await create_video_with_custom_voiceovers_parallel(
        images, 
        audio_paths, 
        output_video,
        TEMP_DIR
    )
    
    # 8. Cleanup
    print("\n7️⃣  Cleaning up...")
    # Keep the final video, remove temp files
    temp_dir = Path(TEMP_DIR)
    for file in temp_dir.glob("*"):
        if file.is_file():
            file.unlink()
    print("  ✓ Cleanup complete")
    
    total_time = time.time() - start_time
    print(f"\n{'='*70}")
    print(f"✅ Video generated: {output_video}")
    print(f"⏱️  Total time: {total_time:.2f}s")
    print(f"{'='*70}\n")


# ========== EXAMPLE JSON ==========

def create_example_json(filename: str = "example_tutorial.json"):
    """Create example JSON with 4 core scene types."""
    
    example = {
        "title": "Modern Data Visualization",
        "author": "Advanced Video Generator",
        "date": r"\today",
        "title_voiceover": "Welcome to our overview of modern data visualization and machine learning diagrams.",
        "slides": [
            {
                "title": "Introduction to Diagrams",
                "scene": "intro",
                "voiceover": "Today we explore several advanced visualization techniques, ranging from machine learning systems to professional statistical charts and automated imagery.",
                "content": {
                    "subtitle": "44 Professional Scene Types",
                    "description": "Demonstrating a selection of our most powerful visualization modules."
                }
            },
            {
                "title": "ASR System Combination",
                "scene": "system_combination",
                "voiceover": "ASR system combination involves two main phases. In training, output from multiple models is combined to estimate optimal parameters. In validation, these guide the algorithm to decode the best word sequence.",
                "content": {
                    "training": {
                        "main_block": "System Combination",
                        "asr_inputs": ["$ASR_1$", "$ASR_2$", "$ASR_N$"],
                        "output": r"$\theta_0,\dots,\theta_M$\\Estimated Parameters",
                        "label": "System Combination - Training"
                    },
                    "validation": {
                        "main_block": r"\textbf{System Combination \\Algorithm}\\Estimated Parameters\\from training",
                        "asr_inputs": ["$ASR_1$", "$ASR_2$", "$ASR_N$"],
                        "word_labels": ["@", "b", "z", "c", "a", "b", "c"],
                        "best_word": r"Best Word Sequence\\$\arg\max$",
                        "connection_label": "Used in validation",
                        "label": "System Combination - Validation"
                    }
                }
            },
            {
                "title": "Community Contributions",
                "scene": "bar_chart_horizontal",
                "voiceover": "Our bar chart module renders professional statistical data. Here we see contributions at LaTeX-Community.org, highlighting peak activity in topics and posts across major categories.",
                "content": {
                    "title": "Contributions per category at LaTeX-Community.org",
                    "categories": ["LaTeX", "Tools", "Distributions", "Editors"],
                    "series": [
                        {
                            "name": "Topics",
                            "values": [57727, 5672, 2193, 11106]
                        },
                        {
                            "name": "Posts",
                            "values": [14320, 1615, 560, 3075]
                        }
                    ]
                }
            },
            {
                "title": "Labeled Educational Diagram",
                "scene": "labeled_diagram",
                "voiceover": "Our labeled diagram scene allows for precise educational callouts. Here we see a visualization of a human heart, with key components like the aorta and ventricles identified using our TikZ-based labeling system.",
                "content": {
                    "image_keyword": "human heart diagram",
                    "labels": [
                        {"text": "Aorta", "x": 0.5, "y": 0.8, "anchor": "south"},
                        {"text": "Pulmonary Artery", "x": 0.3, "y": 0.6, "anchor": "east"},
                        {"text": "Left Ventricle", "x": 0.7, "y": 0.3, "anchor": "west"}
                    ]
                }
            },
            {
                "title": "4-Step Process Gallery",
                "scene": "process_gallery",
                "voiceover": "The process gallery is ideal for cycles or workflows. Here we visualize the 4 stages of a butterfly's life cycle: egg, larva, pupa, and finally, the adult butterfly, each with its own automated high-resolution image.",
                "content": {
                    "image_keyword1": "butterfly egg on leaf",
                    "caption1": "The development begins as a tiny egg.",
                    "image_keyword2": "caterpillar larva",
                    "caption2": "The larva hatches and begins feeding.",
                    "image_keyword3": "butterfly chrysalis pupa",
                    "caption3": "The pupa stage involves radical transformation.",
                    "image_keyword4": "monarch butterfly adult",
                    "caption4": "The adult emerges to complete the cycle."
                }
            },
            {
                "title": "Space Exploration Goals",
                "scene": "image_bullets",
                "voiceover": "Our image bullets scene allows for professional side-by-side layouts. Here we list space exploration goals alongside a high-resolution capture from the Hubble telescope, all sourced automatically.",
                "content": {
                    "bullets": [
                        "Searching for habitable exoplanets",
                        "Mapping distant galaxies",
                        "Understanding cosmic inflation",
                        "Studying black hole dynamics"
                    ],
                    "image_keyword": "hubble space telescope",
                    "image_side": "right"
                }
            },
            {
                "title": "Dual Perspective: Rows",
                "scene": "dual_image_rows",
                "voiceover": "Our dual row layout allows for comparative analysis in a stacked format. Here we see the evolution of architecture from ancient stone structures to modern sustainable glass designs, each with its own descriptive context.",
                "content": {
                    "text1": "Ancient stone architecture: Built to last for millennia.",
                    "image_keyword1": "ancient greek temple",
                    "text2": "Modern glass skyscraper: Reaching for the clouds with sustainable technology.",
                    "image_keyword2": "modern glass building"
                }
            },
            {
                "title": "Dual Perspective: Columns",
                "scene": "dual_image_cols",
                "voiceover": "For direct side-by-side comparison, the dual column layout is ideal. Here we compare the vastness of the ocean with the complex life of a coral reef, both rendered in professional high-resolution.",
                "content": {
                    "image_keyword1": "deep ocean aerial",
                    "image_keyword2": "coral reef underwater"
                }
            },
            {
                "title": "Automated Nature Sourcing",
                "scene": "image_under_text",
                "voiceover": "Finally, we demonstrate automated content sourcing. By simply providing the keyword 'mountain landscape', our system fetches real-world imagery from Wikimedia Commons and centers it under your description.",
                "content": {
                    "text": "The majesty of nature captured automatically through our keyword-based sourcing system.",
                    "image_keyword": "mountain landscape"
                }
            }
        ]
    }
    
    import json
    with open(filename, 'w') as f:
        json.dump(example, f, indent=2)
    
    print(f"✓ Example JSON created: {filename}")
    return filename


# ========== MAIN ==========

if __name__ == "__main__":
    import sys
    
    # Create temp directory
    Path(TEMP_DIR).mkdir(exist_ok=True)
    
    if len(sys.argv) > 1:
        json_file = sys.argv[1]
        output_video = sys.argv[2] if len(sys.argv) > 2 else "output.mp4"
    else:
        # Create example
        print("No JSON provided. Creating example...")
        create_example_json("example_tutorial.json")
        json_file = "example_tutorial.json"
        output_video = "example_tutorial.mp4"
    
    asyncio.run(generate_video_from_json(json_file, output_video))
