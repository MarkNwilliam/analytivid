'''
Scene 43: Labeled Diagram (Callouts) - Gemini 3 Enhanced
Uses Gemini 3 Flash with Vision to automatically position YOUR labels on an image.
'''
import os
import json
import base64
from datetime import datetime
from pathlib import Path
from google import genai
from typing import Dict, List, Any

DEBUG_MODE = True

def debug_log(message="", level="INFO"):
    if DEBUG_MODE:
        timestamp = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        print(f"[{timestamp}] [{level}] {message}")

def analyze_image_with_gemini_3_and_labels(image_path, label_texts):
    debug_log(f"Starting Gemini 3 analysis for image: {image_path}", "DEBUG")
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        debug_log("No API key found", "ERROR")
        return []

    client = genai.Client(api_key=api_key)
    
    try:
        with open(image_path, "rb") as f:
            image_data = f.read()
        
        prompt = f"""
        Analyze the provided image and identify the precise (x, y) coordinates for the following labels: {label_texts}.
        
        CRITICAL COORDINATE SYSTEM:
        - The coordinates MUST be normalized between 0.0 and 1.0.
        - (0.0, 0.0) represents the BOTTOM-LEFT corner of the image.
        - (0.5, 0.5) represents the EXACT CENTER.
        - (1.0, 1.0) represents the TOP-RIGHT corner.
        
        For each label, find the specific part of the image it describes and provide:
        1. "x": horizontal position (0-1).
        2. "y": vertical position (0-1).
        3. "anchor": The side of the point where the label box should be placed (e.g., 'north', 'south east').
        4. "original_label": The exact text from the provided list.
        
        Return the result as a raw JSON list of objects. Do not include markdown formatting or any text other than the JSON.
        """
        
        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents=[
                prompt,
                genai.types.Part.from_bytes(data=image_data, mime_type="image/jpeg")
            ]
        )
        
        # Robust JSON cleaning
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            if text.endswith("```"):
                text = text.rsplit("\n", 1)[0]
        text = text.replace("json", "", 1).strip()
        
        positions = json.loads(text)
        debug_log(f"Successfully parsed {len(positions)} positions from AI", "INFO")
        return positions
    except Exception as e:
        debug_log(f"Gemini analysis failed: {e}", "ERROR")
        return []

def generate_labeled_diagram_ai(slide=None):
    data = slide.get('content', {})
    image_path = data.get('image', '')
    labels = data.get('labels', [])
    
    content = ['\\begin{center}']
    
    if image_path and os.path.exists(image_path):
        label_texts = []
        for l in labels:
            if isinstance(l, str): label_texts.append(l)
            elif isinstance(l, dict): label_texts.append(l.get('text', ''))
            
        ai_positions = analyze_image_with_gemini_3_and_labels(image_path, label_texts)
        
        safe_path = image_path.replace('\\', '/')
        content.append('\\begin{adjustbox}{max width=0.9\\textwidth, max height=0.75\\textheight, keepaspectratio}')
        content.append('\\begin{tikzpicture}')
        content.append(f'  \\node[anchor=south west, inner sep=0] (image) at (0,0) {{\\includegraphics[width=12cm, height=8cm, keepaspectratio]{{{safe_path}}}}};')
        content.append('  \\begin{scope}[x={(image.south east)}, y={(image.north west)}]')
        
        for i, label in enumerate(labels):
            _text = label if isinstance(label, str) else label.get('text', '')
            safe_text = _text.replace('&', '\\&').replace('_', '\\_').replace('%', '\\%')
            
            # Determine position
            x, y, anchor = 0.5, 0.5, 'center'
            has_ai_pos = False
            
            if i < len(ai_positions):
                pos = ai_positions[i]
                x = pos.get('x', 0.5)
                y = pos.get('y', 0.5)
                anchor = pos.get('anchor', 'center')
                has_ai_pos = True
            elif isinstance(label, dict):
                x = label.get('x', 0.5)
                y = label.get('y', 0.5)
                anchor = label.get('anchor', 'center')
                has_ai_pos = True
            
            # Draw callout and label
            label_offset = 0.08
            content.append(f'    % Label: {safe_text}')
            content.append(f'    \\draw[ultra thick, white, -stealth] ({x},{y}+ {label_offset}) -- ({x},{y});')
            content.append(f'    \\node[anchor={anchor}, fill=white, fill opacity=0.9, text opacity=1, rounded corners=3pt, inner sep=4pt, font=\\small\\sffamily\\bfseries, blur shadow] at ({x},{y}+ {label_offset}) {{{safe_text}}};')
            
        content.append('  \\end{scope}')
        content.append('\\end{tikzpicture}')
        content.append('\\end{adjustbox}')
    else:
        content.append('\\textcolor{gray}{[Image not found: ' + str(image_path) + ']}')
        
    content.append('\\end{center}')
    return content
