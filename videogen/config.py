# config.py
"""Global configuration for the video pipeline"""

# ========== PROJECT SETTINGS ==========
PROJECT_NAME = "Tutorial Generator"

# ========== PATHS ==========
TEMP_DIR = "temp_files"          # Temporary files directory
OUTPUT_DIR = "output"            # Final output directory
AUDIO_CACHE_DIR = "audio_cache"  # Cache for generated audio

# ========== VIDEO SETTINGS ==========
VIDEO_SETTINGS = {
    "fps": 30,
    "codec": "libx264",
    "audio_codec": "aac",
    "resolution": (1920, 1080),  # Full HD resolution
    "dpi": 300,                  # High DPI for crisp text
}

# ========== AUDIO SETTINGS ==========
AUDIO_SETTINGS = {
    "voice": "en-US-AndrewNeural",  # Edge TTS voice (natural, professional)
    "speed": 1.0,                   # Playback speed
    "title_duration": 4.0,          # Title slide (seconds)
    "outline_duration": 3.0,        # Outline slide (seconds)
    "default_duration": 6.0,        # Default slide (seconds)
    "audio_bitrate": "192k",        # Audio quality
    "sample_rate": 44100,           # Audio sample rate
}

# ========== BEAMER SETTINGS ==========
BEAMER_SETTINGS = {
    "theme": "Madrid",
    "colortheme": "dolphin",
    "aspect_ratio": "169",         # 16:9 aspect ratio
    "font_size": "11pt",
}

# ========== SCENE TYPE MAPPING ==========
SCENE_TYPE_MAP = {
    "columns": "explainer",
    "table": "comparison",
    "definition": "explainer",
    "diagram": "explainer",
    "title": "intro",
    "text": "bullet"
}