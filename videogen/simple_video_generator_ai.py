#!/usr/bin/env python3
"""
AI-POWERED VIDEO GENERATOR - AZURE OPENAI EDITION
Integrates Azure OpenAI to generate presentation JSON from natural language prompts.
Then creates professional educational videos with 40+ scene types.
"""
import json
import os
import subprocess
import asyncio
import time
from pathlib import Path
from typing import List, Dict
import edge_tts
import fitz
from dotenv import load_dotenv
load_dotenv()

# --- AI PROVIDER SELECTION ---
USE_AZURE_OPENAI = True # Set to False to switch back to Gemini

# Import Azure OpenAI
from openai import AzureOpenAI

# Import the NEW Google GenAI package (for fallback)
from google import genai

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
    generate_labeled_diagram_ai,
    generate_process_gallery,
    generate_triangular_triad,
    generate_labeled_diagram,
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
    generate_code_explainer,
    generate_concept_formula,
    generate_range_chart,
    generate_content_layout,
    generate_growth_curve,
    generate_data_chart
)

# Import image fetching logic
from image_scenes_v2 import get_wikimedia_images_parallel

# ========== CONFIGURATION ========== 
TEMP_DIR = "temp_video_assets"
VOICE = "en-US-GuyNeural"
OUTPUT_DIR = Path.cwd()

# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-5-mini")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")

# Initialize Azure OpenAI Client
azure_client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    api_version=AZURE_OPENAI_API_VERSION,
    azure_endpoint=AZURE_OPENAI_ENDPOINT
)

# Gemini Configuration (Commented out but kept in code)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
gemini_client = None
if GEMINI_API_KEY:
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)

# ========== AI INTEGRATION ========== 

SCENE_TYPES_GUIDE = """
===== COMPLETE SCENE TYPE REFERENCE (ALL 72 TYPES AVAILABLE) =====

IMPORTANT: The content fields below show the JSON STRUCTURE, not actual text. Use your own meaningful content. NEVER copy placeholder text like "Max 10 words" or "Step 1" literally — replace with real content.

=== TEXT & INFO SLIDES ===
1. intro: Title slide. Content: {"subtitle": "Your subtitle here (max 10 words)", "description": "Brief context"}
2. bullet: Bullet points. Content: {"bullets": ["First point", "Second point"], "image_keyword": "optional search term"}
3. comparison: Side-by-side table. Content: {"headers": ["Column A", "Column B"], "rows": [["Row 1A", "Row 1B"], ["Row 2A", "Row 2B"]]}
4. content_layout: Flexible content layout. Content: {"blocks": [{"type": "paragraph", "text": "Your content text"}, {"type": "heading", "text": "Section heading"}]}
5. code_explainer: Code with explanation. Content: {"language": "Python", "code": "your code here", "explanation": "What this code does"}
6. code_annotation: Annotated code. Content: {"language": "python", "code": "...", "annotations": [{"line": 4, "text": "explanation"}]}

=== DIAGRAM SLIDES ===
7. flowchart: Flowchart. Content: {"nodes": [{"id": "n1", "label": "Start"}], "edges": [{"from": "n1", "to": "n2", "label": "Yes"}]}
8. tikz_flowchart: Advanced TikZ flowchart. Content: {"nodes": [...], "edges": [...], "title": "..."}
9. selection_flowchart: Selection/decision flowchart. Content: {"title": "...", "decision": "...", "branches": [{"label": "Yes", "action": "..."}, {"label": "No", "action": "..."}]}
10. consort_flowchart: CONSORT clinical trial flow. Content similar to flowchart
11. protocol_flowchart: Protocol sequence flowchart
12. process_flow: Process flow diagram. Content: {"title": "...", "steps": ["Step 1", "Step 2", "Step 3", ...]}
13. data_flow: Data flow diagram. Content: {"title": "...", "processes": [...], "data_stores": [...], "external_entities": [...], "flows": [...]}
14. dfd_diagram: Data Flow Diagram (DFD). Content: {"title": "...", "external_entities": [...], "processes": [...], "data_stores": [...]}
15. intercept_flow: Intercept flow diagram. Content: {"l_top": "Sender", "l_bot": "Receiver", "r_top": "Processor", "r_bot": "Handler", "label_intercept": "intercept"}

=== HIERARCHY & STRUCTURE ===
16. hierarchy_tree: Org charts / file systems / taxonomies. Content: {"name": "Root", "desc": "Subtitle", "children": [{"name": "Child", "desc": "...", "children": []}]}
17. directory_structure: File directory tree. Content: {"root": {"name": "project", "children": [{"name": "src", "children": [...]}]}}
18. full_mindmap: Full mind map. Content: {"root": "Topic", "children": [{"name": "Branch", "children": [...]}]}
19. mindmap_2level: Simple 2-level mind map. Content: {"root": "Topic", "branches": [{"name": "B1", "subs": ["S1", "S2"]}]}
20. scenario_tree: Decision scenario tree. Content: {"root_node": "Start", "scenarios": [{"scenario_title": "Option A", "outcomes": ["Win", "Lose"]}]}
21. decision_tree: Decision tree. Content: {"title": "...", "nodes": [...], "edges": [...]}

=== COMPARISON & ANALYSIS ===
22. matrix_graph: 2x2 SWOT/grid. Content: {"title": "SWOT", "matrix": [["Strength","Weakness"],["Opportunity","Threat"]]}
23. venn_diagram: Venn diagram (2-3 sets). Content: {"sets": [{"name": "A", "items": ["1","2"]}, {"name": "B", "items": ["2","3"]}]}
24. fishbone: Cause-effect (Ishikawa). Content: {"effect": "Problem", "categories": [{"name": "People", "causes": ["Cause 1","Cause 2"]}]}
25. priority_diagram: Priority matrix. Content: {"steps": ["Urgent", "Important", "Later"]}
26. porter_model: Porter's Five Forces. Content: {"title": "Industry Analysis", "forces": [{"name": "Rivalry", "level": "High", "description": "..."}]}

=== TIMELINES & SEQUENCES ===
27. timeline_horizontal: Horizontal timeline. Content: {"events": [{"date": "2024", "label": "Launch", "desc": "Details"}]}
28. sequence_timeline: Sequence/interaction diagram. Content: {"participants": ["User","Server","DB"], "events": [{"from": "User", "to": "Server", "label": "Request"}]}
29. state_machine: State machine. Content: {"states": [{"id": "s1", "label": "IDLE", "type": "initial"}], "transitions": [{"from": "s1", "to": "s2", "label": "trigger"}]}
30. growth_curve: Growth/decline curves. Content: {"curve_type": "growth|decline|bell|s_curve", "annotations": [{"label": "Peak", "description": "..."}]}
31. range_chart: Categorized ranges. Content: {"title_label": "Status Codes", "ranges": [{"category": "2xx", "range": "200-299", "description": "Success"}]}

=== TECHNICAL & SCIENCE ===
32. formula: Formula display. Content: {"formula": "E=mc^2", "description": "..."}
33. formula_breakdown: Step-by-step formula explainer. Content: {"formula": "E=mc^2", "parts": [{"symbol": "E", "name": "Energy", "description": "Joules"}]}
34. math: Math scene. Content: {"equation": "x = (-b+-sqrt(b^2-4ac))/(2a)", "description": "..."}
35. math_problem: Step-by-step math solution. Content: {"question": "Solve for x", "steps": [{"expression": "2x=4", "explanation": "Divide both sides"}]}
36. concept_formula: Conceptual (non-math) formulas. Content: {"formula": "E + H = S", "parts": [{"symbol": "E", "meaning": "Effort"}]}
37. chemistry_reaction: Chemical reactions. Content: {"title": "Reaction", "equation": "2H2 + O2 -> 2H2O"}
38. chemistry_explainer: Molecule/compound explainer. Content: {"formula": "H2O", "structure": "O(-[1]H)(-[7]H)", "properties": [{"key": "Molar Mass", "value": "18g"}]}

=== NETWORKS & SYSTEMS ===
39. network_diagram: Network topology. Content: {"title": "Network", "nodes": [...], "connections": [...]}
40. navigation_diagram: INS/IMU navigation. Content: {"central_block": {"text": "Navigation"}, "inputs": [...], "outputs": [...]}
41. layered_stack: Tech stacks / OSI layers. Content: {"layers": [{"title": "Application", "desc": "User interface", "badge": "L7"}]}
42. abstraction_levels: Multi-level abstraction. Content: {"box1": {"title": "High Level", "items": ["Concept"]}, ...}
43. pera_diagram: PERA/SCADA architecture levels. Content: {"levels": [{"label": "Level 5", "description": {"text": "Enterprise"}}]}

=== BUSINESS & MARKETING ===
44. supply_chain_marketing: Marketing/supply chain. Content: {"root": {"text": "Manufacturer", "children": [{"text": "Retailer A", "id": "r1"}]}}
45. financial_markets: Financial market diagram. Content: {"lender": "Banks", "borrower": "Companies", "market": "Stock Market"}
46. doa_diagram: Direction-of-Arrival matrix. Content: {"input": "X", "output": "Y", "nodes": {...}}
47. system_combination: ASR/system combination. Content: {"training": {"main_block": "Combiner", "asr_inputs": [...]}, "validation": {...}}

=== DIAGRAMS WITH IMAGES ===
48. image_explainer: Image with explanation. Content: {"image": "...", "image_keyword": "search term", "text": "explanation"}
49. image_under_text: Image below text. Content: {"text": "Description", "image_keyword": "search term"}
50. image_bullets: Image with bullet points side-by-side. Content: {"bullets": [...], "image_keyword": "search term", "image_side": "left|right"}
51. dual_image_rows: Two images stacked. Content: {"text1": "...", "image_keyword1": "...", "text2": "...", "image_keyword2": "..."}
52. dual_image_cols: Two images side-by-side. Content: {"image_keyword1": "...", "image_keyword2": "..."}
53. labeled_diagram: Image with labeled callouts. Content: {"image": "...", "image_keyword": "...", "labels": [{"text": "Aorta", "x": 0.5, "y": 0.8}]}
54. labeled_diagram_ai: AI auto-labeled diagram (uses Gemini Vision). Content: {"image": "...", "labels": ["Label1", "Label2"]}
55. process_gallery: Gallery of process step images. Content: {"image_keyword1": "...", "caption1": "...", "image_keyword2": "...", "caption2": "..."}

=== CIRCULAR & CONSTELLATION ===
56. circular_diagram: Circular diagram. Content: {"title": "...", "sectors": [{"label": "Phase 1", "pct": 25}]}
57. circular_smart: Smart circular cycle. Content: {"steps": ["Plan", "Do", "Check", "Act"]}
58. horizontal_flow: Horizontal process flow. Content: {"steps": ["Step 1", "Step 2", "Step 3"]}
59. constellation: Hub-and-spoke diagram. Content: {"center": "Main Hub", "satellites": ["Node A", "Node B", "Node C"]}
60. triangular_triad: Core triples / synergy triangle. Content: {"items": [{"name": "A", "desc": "..."}, {"name": "B"}, {"name": "C"}]}

=== CHARTS ===
61. bar_chart_horizontal: Horizontal bar chart. Content: {"title": "...", "categories": [...], "series": [{"name": "S1", "values": [10, 20]}]}
62. data_chart: Embedded chart image. Content: {"chart_image": "path.png", "chart_title": "...", "insights": ["Key finding 1"]}

=== COURSE & ASSESSMENT ===
63. quiz: Quiz / multiple choice / true-false / fill-blank. Content: {"question": "...", "type": "multiple_choice|true_false|fill_blank", "options": ["A","B","C"], "answer": "B", "explanation": "..."}
64. key_takeaways: Summary / recap slide. Content: {"title": "...", "takeaways": ["Point 1", "Point 2", ...]}
65. definition_card: Vocabulary term + definition + example. Content: {"term": "...", "definition": "...", "example": "...", "category": "..."}
66. stats_highlight: Big number callouts (1-4 stats). Content: {"title": "...", "stats": [{"number": "85%", "label": "Faster"}, ...]}
67. checklist: Numbered steps with checkmarks. Content: {"title": "...", "steps": ["Step 1", "Step 2", ...]}
68. quote_callout: Expert quote or important note box. Content: {"quote": "...", "author": "...", "source": "..."}
69. before_after: Side-by-side transformation. Content: {"before": {"title": "Old", "items": ["..."]}, "after": {"title": "New", "items": ["..."]}}
70. code_output: Code on left, terminal output on right. Content: {"code": "...", "output": "...", "language": "Python"}
71. architecture_diagram: System layers stacked vertically. Content: {"title": "...", "layers": ["Frontend", "API", "Database"]}
72. gantt_chart: Project timeline with milestone bars. Content: {"title": "...", "tasks": [{"name": "Design", "start": 0, "end": 25}, ...]}
"""

JSON_STRUCTURE_TEMPLATE = """
{
  "title": "Presentation Title",
  "author": "Author Name",
  "date": "\\\\today",
  "title_voiceover": "Opening narration for title slide",
  "slides": [
    {
      "title": "Slide Title",
      "scene": "scene_type",
      "voiceover": "What to say during this slide (natural, conversational)",
      "content": {
        // Scene-specific content structure
      }
    }
  ]
}
"""

SYSTEM_PROMPT = f"""
You are a senior professor and professional content designer creating in-depth video tutorials. You have access to 72 scene types.

===== BUSINESS VIDEO TEMPLATES (USE THESE FORMATS) =====

--- REPORTS & UPDATES ---
1. WEEKLY REPORT: intro → stats_highlight (this week's numbers) → comparison (vs last week) → bullet (wins) → checklist (next week priorities) → bullet (summary)
2. PROJECT STATUS: intro → timeline_horizontal (milestones) → state_machine (workflow) → comparison (planned vs actual) → circular_smart (sprint cycle) → bullet (next steps)
3. CLIENT UPDATE: intro → stats_highlight (client metrics) → comparison (before/after our work) → key_takeaways (results) → checklist (recommended next steps) → bullet (summary)
4. OKR CHECK-IN: intro → stats_highlight (current vs target) → bar_chart_horizontal (progress by KR) → comparison (on track vs at risk) → priority_diagram (focus areas) → bullet (summary)

--- MEETINGS & EVENTS ---
5. MEETING RECAP: intro → bullet (agenda) → content_layout (discussion) → priority_diagram (action items) → bullet (decisions)
6. SPRINT DEMO: intro → content_layout (what we built) → stats_highlight (impact metrics) → flowchart (how it works) → bullet (what's next)
7. ALL-HANDS: intro → stats_highlight (company metrics) → timeline_horizontal (recent wins) → layered_stack (org updates) → circular_smart (culture) → bullet (looking ahead)

--- TRAINING & ONBOARDING ---
8. EMPLOYEE ONBOARDING: intro → content_layout (overview) → layered_stack (org structure) → flowchart (process) → hierarchy_tree (teams) → circular_smart (culture) → comparison → bullet (summary)
9. TRAINING MODULE: intro → content_layout → code_explainer → flowchart → formula/math → comparison → image_explainer → timeline_horizontal → fishbone → layered_stack → bullet
10. PROCESS EXPLAINER: intro → flowchart (current process) → fishbone (pain points) → before_after (improved process) → checklist (implementation steps) → bullet (summary)

--- PRODUCT & TECH ---
11. PRODUCT LAUNCH: intro → image_explainer → comparison (vs competitors) → matrix_graph (positioning) → content_layout (features) → bullet (roadmap)
12. FEATURE ANNOUNCEMENT: intro → content_layout (what's new) → before_after (old vs new) → stats_highlight (impact) → flowchart (how to use) → bullet (what's next)
13. TECH ARCHITECTURE: intro → layered_stack → network_diagram → data_flow → flowchart → sequence_timeline → bullet
14. INCIDENT POST-MORTEM: intro → timeline_horizontal (what happened) → flowchart (root cause) → fishbone (contributing factors) → before_after (fix applied) → checklist (prevention steps) → bullet (lessons learned)

--- DATA & ANALYSIS ---
15. DATA ANALYSIS: intro → stats_highlight (key metrics) → bar_chart_horizontal/data_chart → comparison (period-over-period or segment) → key_takeaways (findings) → checklist (recommendations) → bullet (summary)
16. COMPETITIVE ANALYSIS: intro → comparison (us vs them) → matrix_graph (positioning) → venn_diagram (overlap/differentiation) → key_takeaways (advantages) → bullet (strategy)
17. BUDGET REVIEW: intro → stats_highlight (budget vs actual) → bar_chart_horizontal (spend by category) → comparison (quarter-over-quarter) → priority_diagram (reallocation) → bullet (summary)

{SCENE_TYPES_GUIDE}

**CRITICAL JSON STRUCTURE:**
{JSON_STRUCTURE_TEMPLATE}

**RULES:**
1. Return ONLY valid JSON.
2. SELECT from business templates above. Never repeat same scene type twice in a row.
3. NEVER use placeholder text in slides. Replace all examples like "Max 10 words", "Step 1", "Your subtitle here", "Brief context", "..." with REAL meaningful content. Every text field must contain actual words that belong in the final video.
3. VOICEOVERS: Write 80-150 words per slide. These are NARRATION SCRIPTS — write them the way a professional video narrator speaks, NOT the way an AI writes.

VOICEOVER QUALITY RULES:
- COHESION: Every voiceover should connect to the one before it. If the previous slide introduced a concept, this slide expands on it. If the previous slide stated a problem, this slide provides the solution. The narration should feel like one continuous story, not disconnected facts.
- FLOW: Use natural spoken transitions between ideas. Link sentences with cause/effect, contrast, or sequence. "This means...", "The result is...", "Here's what changes...", "What this looks like in practice..."
- VOICE: Write like someone who knows the subject and respects the audience's time. Confident, warm, specific. No fluff, no filler, no hedging.
- RHYTHM: Vary sentence length. Short punchy sentences for emphasis. Longer ones for explanation. Read it out loud — if you stumble, rewrite it.
- SPECIFICITY: Use concrete numbers, names, examples. "85% of teams" not "most teams". "Every Tuesday at 10am" not "regularly".
- STRUCTURE per slide: Open with the key point. Explain it in 1-2 sentences. Give a concrete example or specific detail. Close with why it matters or what happens next.

NEVER write voiceovers that sound like:
- An AI listing features ("This slide covers X, Y, and Z")
- A textbook defining terms ("Company culture is defined as...")
- A motivational poster ("Together we can achieve greatness!")
- A tutorial walking through a UI ("Now click on the button...")

ALWAYS write voiceovers that sound like:
- A colleague explaining something they know well
- A documentary narrator describing what's happening
- A manager giving a clear, specific briefing
4. Add "image_keyword" whenever a photo helps.
5. MINIMAL TEXT IN DIAGRAMS: 2-4 word labels.
6. SLIDE COUNT TARGETS:
   - Training/educational videos: 12-18 slides (depth > breadth)
   - Status/meeting videos: 5-8 slides
   - Quick explainers: 6-10 slides
   DO NOT exceed these ranges. Fewer slides with deeper content is always better.
7. FIRST: "intro". LAST: "bullet" summary.
8. Use flowchart/decision_tree/state_machine for processes. Use comparison/matrix_graph/fishbone for alternatives. Use timeline_horizontal/sequence_timeline for timelines.
9. Every 3-4 slides, use a different scene type to keep visual variety.
10. DATA VIDEOS: When the prompt contains data analysis insights, metrics, charts, and comparisons, use the DATA ANALYSIS template. This is a DATA EXPLAINER VIDEO — tell a story, not just show charts. Use these scene types to explain the data:
    - "definition_card" to explain what each metric means and why it matters
    - "architecture_diagram" to show data pipeline or system context
    - "flowchart" to explain the analysis process or decision flow
    - "before_after" for period-over-period or transformation comparisons
    - "content_layout" for detailed narrative explanations
    - "mindmap_2level" to show how metrics relate to each other
    - "venn_diagram" for overlapping segments
    - "quote_callout" for important findings or expert perspectives
    - "stats_highlight" for headline numbers
    - "comparison" for side-by-side data breakdowns
    - "key_takeaways" for insights summary
    - "checklist" for recommendations
    - "data_chart" / "bar_chart_horizontal" for the actual visualizations
    Cite specific numbers. Connect insights across slides. Target 10-15 slides.
11. CONTENT LENGTH LIMITS (CRITICAL — prevents slide overflow):
    - Bullet point items: MAX 8-12 words each. Short, punchy statements.
    - Paragraph text: MAX 2 sentences or 30 words total.
    - Column subtitles: MAX 4-5 words.
    - Flowchart/node labels: MAX 3-5 words.
    - Comparison cell text: MAX 8-10 words.
    - Key takeaway text: MAX 10-15 words.
    - Callout/quote text: MAX 1-2 sentences, 20 words max.
    - Intro subtitle: MAX 8-10 words.
    - Content blocks (paragraphs, headings): MAX 30 words per block.
    These limits ensure text fits within Beamer slides without overflow. If you need more detail, use the voiceover to explain — keep slide text minimal.
"""

def generate_json_with_gemini(prompt: str, model_name: str = "gemini-1.5-flash") -> Dict:
    """
    Fallback to Gemini for JSON generation.
    """
    if not gemini_client:
        raise ValueError("Gemini API key not set.")
    print(f"\n🤖 [FALLBACK] Generating with Gemini...", file=__import__('sys').stderr)
    
    full_prompt = f"{SYSTEM_PROMPT}\n\nUSER REQUEST: {prompt}"
    
    response = gemini_client.models.generate_content(
        model=model_name, 
        contents=full_prompt,
        config={
            'response_mime_type': 'application/json',
        }
    )
    return json.loads(response.text)

def generate_json_with_azure_openai(prompt: str) -> Dict:
    """
    Use Azure OpenAI to generate presentation JSON.
    """
    print(f"\n🤖 Generating presentation with Azure OpenAI ({AZURE_OPENAI_DEPLOYMENT_NAME})...", file=__import__('sys').stderr)
    
    try:
        response = azure_client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT_NAME,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            response_format={ "type": "json_object" }
        )
        
        result_text = response.choices[0].message.content
        print(f"📄 AI Generated JSON length: {len(result_text)} chars", file=__import__('sys').stderr)
        return json.loads(result_text)
        
    except Exception as e:
        print(f"❌ Azure OpenAI failed: {e}", file=__import__('sys').stderr)
        # Fallback to Gemini if needed
        if gemini_client:
            return generate_json_with_gemini(prompt)
        raise

# Main entry function for the rest of the app
def generate_json_with_ai(prompt: str) -> Dict:
    if USE_AZURE_OPENAI:
        return generate_json_with_azure_openai(prompt)
    else:
        return generate_json_with_gemini(prompt)

# Compatibility wrapper for existing code
def generate_json_with_gemini_WRAPPER(prompt: str, model_name: str = "gemini-3-flash-preview") -> Dict:
    return generate_json_with_ai(prompt)

# ... (rest of simple_video_generator_ai.py)
