#!/usr/bin/env python3
"""
PARALLEL IMAGE DOWNLOADER - COMPATIBLE VERSION
Same function names as original, but with parallel downloading
"""

import requests
import os
import urllib.parse
import time
from PIL import Image
import random
import concurrent.futures
from pathlib import Path
import hashlib
import json

# Directory to store downloaded images
IMAGE_DIR = "downloaded_images"

# Supported formats that PIL can convert
CONVERTIBLE_FORMATS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}

# SVG conversion
SVG_CONVERSION_AVAILABLE = False
try:
    import cairosvg
    SVG_CONVERSION_AVAILABLE = True
except ImportError:
    pass

# Multiple User-Agent strings to rotate
USER_AGENTS = [
    # Chrome Windows
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    # Chrome macOS
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # Chrome Linux
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # Firefox
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (X11; Linux x86_64; rv:122.0) Gecko/20100101 Firefox/122.0",
    # Safari
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15",
    # Mobile
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36",
    # Bot-friendly
    "EduVideoBot/2.0 (Educational video generation; contact@example.com)",
]

def get_random_user_agent():
    """Get a random user agent to avoid blocking"""
    return random.choice(USER_AGENTS)

def convert_to_png(input_path, output_path):
    """Convert image to PNG format for LaTeX compatibility"""
    try:
        ext = os.path.splitext(input_path)[1].lower()
        
        # Handle SVG separately
        if ext == '.svg':
            if SVG_CONVERSION_AVAILABLE:
                cairosvg.svg2png(url=input_path, write_to=output_path)
                return True
            else:
                return False
        
        # Handle other formats with PIL
        if ext in CONVERTIBLE_FORMATS:
            img = Image.open(input_path)
            
            # Convert to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                img = background
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Save as PNG
            img.save(output_path, 'PNG', optimize=True)
            return True
        
        return False
        
    except Exception:
        return False

def download_with_retry(url, max_retries=3):
    """Download with multiple retry strategies"""
    
    for attempt in range(max_retries):
        try:
            headers = {
                "User-Agent": get_random_user_agent(),
                "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
                "Accept-Encoding": "gzip, deflate, br",
                "DNT": "1",
                "Connection": "keep-alive",
                "Upgrade-Insecure-Requests": "1"
            }
            
            # Add delay on retries
            if attempt > 0:
                time.sleep((attempt + 1) * 2)
            
            response = requests.get(
                url,
                headers=headers,
                timeout=30,
                allow_redirects=True,
                stream=True
            )
            
            response.raise_for_status()
            return response.content
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code in [403, 429]:
                continue
            return None
        except Exception:
            if attempt < max_retries - 1:
                continue
            return None
    
    return None

def search_wikimedia_commons(keyword, limit=10):
    """Search Wikimedia Commons API"""
    search_url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": keyword,
        "srnamespace": 6,
        "srlimit": limit
    }
    
    headers = {"User-Agent": get_random_user_agent()}
    
    try:
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        data = response.json()
        
        if "query" in data and "search" in data["query"]:
            return data["query"]["search"]
    except:
        pass
    
    return []

def search_wikipedia_articles(keyword, limit=5):
    """Search Wikipedia articles (different from Commons)"""
    search_url = "https://en.wikipedia.org/w/api.php"
    
    # Step 1: Search for articles
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": keyword,
        "srlimit": limit
    }
    
    headers = {"User-Agent": get_random_user_agent()}
    
    try:
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        data = response.json()
        
        if "query" not in data or "search" not in data["query"]:
            return []
        
        articles = data["query"]["search"]
        results = []
        
        # Step 2: Get images from each article
        for article in articles:
            title = article["title"]
            
            image_params = {
                "action": "query",
                "format": "json",
                "titles": title,
                "prop": "images",
                "imlimit": 20
            }
            
            time.sleep(0.1)  # Smaller delay for parallel
            img_response = requests.get(search_url, params=image_params, headers=headers, timeout=10)
            img_data = img_response.json()
            
            pages = img_data.get("query", {}).get("pages", {})
            for page_id, page_data in pages.items():
                if "images" in page_data:
                    for img in page_data["images"][:5]:
                        results.append({"title": img["title"]})
        
        return results[:limit]
        
    except:
        return []

def get_image_url(file_title, source="commons", thumb_width=800):
    """Get direct image URL from file title - with optional thumbnail size"""
    if source == "commons":
        api_url = "https://commons.wikimedia.org/w/api.php"
    else:
        api_url = "https://en.wikipedia.org/w/api.php"
    
    params = {
        "action": "query",
        "format": "json",
        "titles": file_title,
        "prop": "imageinfo",
        "iiprop": "url|mime",
        "iiurlwidth": thumb_width  # REQUEST THUMBNAIL instead of full resolution
    }
    
    headers = {"User-Agent": get_random_user_agent()}
    
    try:
        response = requests.get(api_url, params=params, headers=headers, timeout=10)
        data = response.json()
        pages = data.get("query", {}).get("pages", {})
        
        for page_id, page_data in pages.items():
            if "imageinfo" in page_data and page_data["imageinfo"]:
                info = page_data["imageinfo"][0]
                # Prefer thumbnail URL if available
                thumb_url = info.get("thumburl")
                if thumb_url:
                    return thumb_url, info.get("mime", "unknown")
                # Fallback to full size if no thumbnail
                return info.get("url"), info.get("mime", "unknown")
    except:
        pass
    
    return None, None

# ========== CACHE SYSTEM ==========

IMAGE_CACHE = {}
CACHE_FILE = os.path.join(IMAGE_DIR, "image_cache.json")

def load_cache():
    """Load image cache from disk"""
    global IMAGE_CACHE
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r') as f:
                IMAGE_CACHE = json.load(f)
        except:
            IMAGE_CACHE = {}
    else:
        IMAGE_CACHE = {}

def save_cache():
    """Save image cache to disk"""
    try:
        with open(CACHE_FILE, 'w') as f:
            json.dump(IMAGE_CACHE, f, indent=2)
    except:
        pass

def get_cache_key(keyword):
    """Generate cache key for keyword"""
    return hashlib.md5(keyword.lower().encode()).hexdigest()[:12]

def check_cache(keyword):
    """Check if image is in cache"""
    cache_key = get_cache_key(keyword)
    if cache_key in IMAGE_CACHE:
        cached_path = IMAGE_CACHE[cache_key]
        if os.path.exists(cached_path):
            return cached_path
        else:
            # Remove stale entry
            del IMAGE_CACHE[cache_key]
    return None

def add_to_cache(keyword, image_path):
    """Add image to cache"""
    cache_key = get_cache_key(keyword)
    IMAGE_CACHE[cache_key] = image_path

# ========== PARALLEL DOWNLOAD FUNCTIONS ==========

def download_single_image_worker(keyword):
    """
    Worker function for parallel downloading
    This does the actual downloading for one keyword
    """
    # Check cache first
    cached = check_cache(keyword)
    if cached:
        return keyword, cached, True  # (keyword, path, from_cache)
    
    # Try multiple search strategies
    search_strategies = [
        ("Commons Direct", lambda: search_wikimedia_commons(keyword, 8)),
        ("Wikipedia Articles", lambda: search_wikipedia_articles(keyword, 4)),
        ("Commons Broad", lambda: search_wikimedia_commons(keyword.split()[0], 8)),
    ]
    
    skip_keywords = ['commons-logo', 'edit-clear', 'wikibooks-logo', 'wikimedia-logo', 
                    'crystal', 'gnome', 'nuvola', 'icon']
    
    for strategy_name, search_func in search_strategies:
        results = search_func()
        
        if not results:
            continue
        
        for result in results:
            file_title = result["title"]
            
            # Skip unwanted files
            if any(skip in file_title.lower() for skip in skip_keywords):
                continue
            
            # Determine source
            source = "commons" if "Commons" in strategy_name else "wikipedia"
            
            # Get image URL
            image_url, mime_type = get_image_url(file_title, source)
            
            if not image_url:
                continue
            
            # Create filename
            original_filename = image_url.split('/')[-1].split('?')[0]
            decoded_name = urllib.parse.unquote(original_filename)
            file_ext = os.path.splitext(decoded_name)[1].lower()
            
            # Clean base name
            base_name = os.path.splitext(decoded_name)[0]
            for char in [',', '(', ')', ' ', '&', '%', '#']:
                base_name = base_name.replace(char, '_')
            while '__' in base_name:
                base_name = base_name.replace('__', '_')
            
            final_filename = f"{base_name}.png"
            final_path = os.path.join(IMAGE_DIR, final_filename)
            
            # Check if already exists
            if os.path.exists(final_path):
                add_to_cache(keyword, final_path)
                return keyword, final_path, True
            
            # Download with retry
            content = download_with_retry(image_url, max_retries=2)
            
            if not content:
                continue
            
            # Save temp file
            temp_path = os.path.join(IMAGE_DIR, f"temp_{base_name}{file_ext}")
            
            try:
                with open(temp_path, 'wb') as f:
                    f.write(content)
                
                # Convert to PNG
                if convert_to_png(temp_path, final_path):
                    os.remove(temp_path)
                    
                    # Add to cache
                    add_to_cache(keyword, final_path)
                    return keyword, final_path, False
                else:
                    os.remove(temp_path)
                    
            except Exception:
                if os.path.exists(temp_path):
                    os.remove(temp_path)
    
    return keyword, None, False

def get_wikimedia_images_parallel(keywords, max_workers=5):
    """
    PARALLEL VERSION: Get multiple images in parallel
    Returns: Dict mapping keyword -> image_path (or None)
    """
    print(f"🖼️  Downloading {len(keywords)} images in parallel...")
    print(f"   Workers: {max_workers}")
    
    # Ensure directory exists
    os.makedirs(IMAGE_DIR, exist_ok=True)
    
    # Load cache
    load_cache()
    
    results = {}
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all download tasks
        future_to_keyword = {
            executor.submit(download_single_image_worker, keyword): keyword 
            for keyword in keywords
        }
        
        # Process results as they complete
        for future in concurrent.futures.as_completed(future_to_keyword):
            keyword = future_to_keyword[future]
            try:
                result_keyword, image_path, from_cache = future.result(timeout=45)
                
                if image_path:
                    filename = os.path.basename(image_path)
                    if from_cache:
                        print(f"   ♻️ {keyword}: Cached - {filename}")
                    else:
                        size_kb = os.path.getsize(image_path) / 1024 if os.path.exists(image_path) else 0
                        print(f"   ✓ {keyword}: Downloaded - {filename} ({size_kb:.1f}KB)")
                    results[keyword] = image_path
                else:
                    print(f"   ✗ {keyword}: No image found")
                    results[keyword] = None
                    
            except concurrent.futures.TimeoutError:
                print(f"   ⏰ {keyword}: Timeout after 45s")
                results[keyword] = None
            except Exception as e:
                print(f"   ❌ {keyword}: Error - {type(e).__name__}")
                results[keyword] = None
    
    # Save cache
    save_cache()
    
    success_count = sum(1 for v in results.values() if v is not None)
    print(f"✅ Downloaded {success_count}/{len(keywords)} images successfully")
    
    return results

def get_wikimedia_image(keyword):
    """
    COMPATIBLE FUNCTION: Same name as before, but uses parallel download
    This maintains backward compatibility
    """
    # Ensure directory exists
    os.makedirs(IMAGE_DIR, exist_ok=True)
    load_cache()
    
    print(f"  🖼️  Getting image for: '{keyword}'")
    
    # Check cache first
    cached = check_cache(keyword)
    if cached:
        print(f"    ✓ Using cached image")
        return cached
    
    # Try multiple search strategies (same as original)
    search_strategies = [
        ("Commons Direct", lambda: search_wikimedia_commons(keyword, 10)),
        ("Wikipedia Articles", lambda: search_wikipedia_articles(keyword, 5)),
        ("Commons Broad", lambda: search_wikimedia_commons(keyword.split()[0], 10)),
    ]
    
    skip_keywords = ['commons-logo', 'edit-clear', 'wikibooks-logo', 'wikimedia-logo', 
                    'crystal', 'gnome', 'nuvola', 'icon']
    
    for strategy_name, search_func in search_strategies:
        print(f"    🔍 Strategy: {strategy_name}")
        results = search_func()
        
        if not results:
            print(f"    ⚠ No results from {strategy_name}")
            continue
        
        print(f"    ✓ Found {len(results)} candidates")
        
        # Try each result
        for idx, result in enumerate(results, 1):
            file_title = result["title"]
            
            if any(skip in file_title.lower() for skip in skip_keywords):
                continue
            
            print(f"    [{idx}] Trying: {file_title}")
            
            source = "commons" if "Commons" in strategy_name else "wikipedia"
            image_url, mime_type = get_image_url(file_title, source)
            
            if not image_url:
                print(f"        ⚠ Could not get URL")
                continue
            
            # Create filename
            original_filename = image_url.split('/')[-1].split('?')[0]
            decoded_name = urllib.parse.unquote(original_filename)
            file_ext = os.path.splitext(decoded_name)[1].lower()
            
            # Clean base name
            base_name = os.path.splitext(decoded_name)[0]
            base_name = base_name.replace(',', '_').replace('(', '_').replace(')', '_')
            base_name = base_name.replace(' ', '_').replace('&', 'and')
            while '__' in base_name:
                base_name = base_name.replace('__', '_')
            
            final_filename = f"{base_name}.png"
            final_path = os.path.join(IMAGE_DIR, final_filename)
            
            # Check cache
            if os.path.exists(final_path):
                print(f"        ✓ Using cached: {final_filename}")
                add_to_cache(keyword, final_path)
                return final_path
            
            # Download
            print(f"        📥 Downloading...")
            content = download_with_retry(image_url, max_retries=3)
            
            if not content:
                print(f"        ❌ Download failed")
                continue
            
            # Save and convert
            temp_path = os.path.join(IMAGE_DIR, f"temp_{base_name}{file_ext}")
            try:
                with open(temp_path, 'wb') as f:
                    f.write(content)
                
                if os.path.getsize(temp_path) == 0:
                    print(f"        ❌ Empty file")
                    os.remove(temp_path)
                    continue
                
                size_kb = os.path.getsize(temp_path) / 1024
                print(f"        ✓ Downloaded: {size_kb:.1f} KB")
                
                if convert_to_png(temp_path, final_path):
                    os.remove(temp_path)
                    final_size_kb = os.path.getsize(final_path) / 1024
                    print(f"        ✅ Converted to PNG: {final_size_kb:.1f} KB")
                    print(f"        💾 Saved as: {final_filename}")
                    
                    # Add to cache
                    add_to_cache(keyword, final_path)
                    save_cache()
                    
                    return final_path
                else:
                    os.remove(temp_path)
                    print(f"        ⚠ Trying next image...")
                    continue
                    
            except Exception as e:
                print(f"        ❌ Error: {type(e).__name__}")
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                continue
        
        print(f"    ⚠ All {strategy_name} attempts failed, trying next strategy...")
    
    print(f"    ❌ Could not download any image from any source")
    return None

# ========== SCENE CREATORS (SAME NAMES) ==========

def create_image_text_scene(slide):
    """Scene Type: image_text - Image with title and descriptive text"""
    content = []
    data = slide.get("content", {})
    
    image_keyword = data.get("image_keyword", "")
    image_path = None
    
    if image_keyword:
        print(f"  🖼️  Getting image for: {slide['title']}")
        image_path = get_wikimedia_image(image_keyword)
    
    content.append(r"\begin{columns}[T]")
    content.append(r"\column{0.45\textwidth}")
    content.append(r"\begin{center}")
    
    if image_path:
        abs_path = os.path.abspath(image_path).replace("\\", "/")
        content.append(r"\includegraphics[width=\linewidth,height=0.7\textheight,keepaspectratio]{" + abs_path + "}")
    else:
        content.append(r"\textcolor{gray}{\textit{[Image: " + image_keyword + "]}}")
    
    content.append(r"\end{center}")
    content.append(r"\column{0.5\textwidth}")
    
    text = data.get("text", "")
    if text:
        text = text.replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")
        content.append(text)
    
    content.append(r"\end{columns}")
    return content

def create_image_bullets_scene(slide):
    """Scene Type: image_bullets - Image with title and bullet points"""
    content = []
    data = slide.get("content", {})
    
    image_keyword = data.get("image_keyword", "")
    image_path = None
    
    if image_keyword:
        print(f"  🖼️  Getting image for: {slide['title']}")
        image_path = get_wikimedia_image(image_keyword)
    
    content.append(r"\begin{columns}[T]")
    content.append(r"\column{0.5\textwidth}")
    
    bullets = data.get("bullets", [])
    if bullets:
        content.append(r"\begin{itemize}")
        for bullet in bullets:
            escaped_bullet = bullet.replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")
            content.append(r"    \item " + escaped_bullet)
        content.append(r"\end{itemize}")
    
    content.append(r"\column{0.45\textwidth}")
    content.append(r"\begin{center}")
    
    if image_path:
        abs_path = os.path.abspath(image_path).replace("\\", "/")
        content.append(r"\includegraphics[width=\linewidth,height=0.7\textheight,keepaspectratio]{" + abs_path + "}")
    else:
        content.append(r"\textcolor{gray}{\textit{[Image: " + image_keyword + "]}}")
    
    content.append(r"\end{center}")
    content.append(r"\end{columns}")
    return content

# ========== NEW PARALLEL-OPTIMIZED FUNCTIONS ==========

def create_image_text_scene_parallel(slide, image_cache):
    """Parallel version: Uses pre-downloaded images from cache"""
    content = []
    data = slide.get("content", {})
    
    image_keyword = data.get("image_keyword", "")
    image_path = image_cache.get(image_keyword) if image_keyword else None
    
    content.append(r"\begin{columns}[T]")
    content.append(r"\column{0.45\textwidth}")
    content.append(r"\begin{center}")
    
    if image_path and os.path.exists(image_path):
        abs_path = os.path.abspath(image_path).replace("\\", "/")
        content.append(r"\includegraphics[width=\linewidth,height=0.7\textheight,keepaspectratio]{" + abs_path + "}")
    elif image_keyword:
        content.append(r"\textcolor{gray}{\textit{[Image: " + image_keyword + "]}}")
    
    content.append(r"\end{center}")
    content.append(r"\column{0.5\textwidth}")
    
    text = data.get("text", "")
    if text:
        text = text.replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")
        content.append(text)
    
    content.append(r"\end{columns}")
    return content

def create_image_bullets_scene_parallel(slide, image_cache):
    """Parallel version: Uses pre-downloaded images from cache"""
    content = []
    data = slide.get("content", {})
    
    image_keyword = data.get("image_keyword", "")
    image_path = image_cache.get(image_keyword) if image_keyword else None
    
    content.append(r"\begin{columns}[T]")
    content.append(r"\column{0.5\textwidth}")
    
    bullets = data.get("bullets", [])
    if bullets:
        content.append(r"\begin{itemize}")
        for bullet in bullets:
            escaped_bullet = bullet.replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")
            content.append(r"    \item " + escaped_bullet)
        content.append(r"\end{itemize}")
    
    content.append(r"\column{0.45\textwidth}")
    content.append(r"\begin{center}")
    
    if image_path and os.path.exists(image_path):
        abs_path = os.path.abspath(image_path).replace("\\", "/")
        content.append(r"\includegraphics[width=\linewidth,height=0.7\textheight,keepaspectratio]{" + abs_path + "}")
    elif image_keyword:
        content.append(r"\textcolor{gray}{\textit{[Image: " + image_keyword + "]}}")
    
    content.append(r"\end{center}")
    content.append(r"\end{columns}")
    return content

# ========== INTEGRATION FUNCTIONS (SAME NAMES) ==========

def integrate_image_scenes():
    """Returns the scene creators to be integrated into main videogenerator.py"""
    return {
        "image_text": create_image_text_scene,
        "image_bullets": create_image_bullets_scene
    }

def cleanup_old_files():
    """Clean up old cached files with problematic names"""
    if not os.path.exists(IMAGE_DIR):
        return
    
    for filename in os.listdir(IMAGE_DIR):
        if '%' in filename or ' ' in filename or ',' in filename or filename.startswith('temp_'):
            old_path = os.path.join(IMAGE_DIR, filename)
            os.remove(old_path)

# ========== EXTRACTION FUNCTION ==========

def extract_image_keywords(json_data):
    """Extract all image keywords from JSON presentation"""
    keywords = set()
    
    for section in json_data.get("sections", []):
        for slide in section.get("slides", []):
            slide_type = slide.get("type", "")
            content = slide.get("content", {})
            
            if isinstance(content, dict) and slide_type in ["image_text", "image_bullets"]:
                keyword = content.get("image_keyword", "")
                if keyword and keyword.strip():
                    keywords.add(keyword.strip())
    
    return list(keywords)

# ========== TEST ==========

def test_image_search():
    """Test the image search"""
    print("Testing image search...")
    print("=" * 60)
    
    cleanup_old_files()
    
    # Test parallel download
    test_keywords = ["machine learning", "python programming", "neural network"]
    
    print(f"\n🚀 Testing PARALLEL download of {len(test_keywords)} images")
    start_time = time.time()
    image_cache = get_wikimedia_images_parallel(test_keywords, max_workers=3)
    parallel_time = time.time() - start_time
    
    print(f"\n⏱️  Parallel download time: {parallel_time:.1f}s")
    print(f"\n📊 Results:")
    for keyword, path in image_cache.items():
        if path:
            size_kb = os.path.getsize(path) / 1024 if os.path.exists(path) else 0
            print(f"  ✓ {keyword}: {os.path.basename(path)} ({size_kb:.1f}KB)")
        else:
            print(f"  ✗ {keyword}: Failed")
    
    print("\n" + "=" * 60)
    print("✅ Testing complete!")

if __name__ == "__main__":
    test_image_search()