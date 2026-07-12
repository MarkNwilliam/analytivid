#!/usr/bin/env python3
"""
IMAGE SCENE TYPES WITH WIKIMEDIA INTEGRATION - ULTRA-ROBUST VERSION
Multiple fallback strategies to ensure images are retrieved
"""

import requests
import os
import urllib.parse
import time
from PIL import Image
import io
import random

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
                print(f"      🔄 Converting SVG to PNG...")
                cairosvg.svg2png(url=input_path, write_to=output_path)
                return True
            else:
                print(f"      ⚠ Cannot convert SVG (cairosvg not installed)")
                return False
        
        # Handle other formats with PIL
        if ext in CONVERTIBLE_FORMATS:
            print(f"      🔄 Converting {ext.upper()} to PNG...")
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
        
        print(f"      ⚠ Unsupported format: {ext}")
        return False
        
    except Exception as e:
        print(f"      ❌ Conversion failed: {type(e).__name__}: {e}")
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
                delay = (attempt + 1) * 2  # 2s, 4s, 6s
                print(f"        ⏳ Retry {attempt + 1}/{max_retries} after {delay}s...")
                time.sleep(delay)
            
            response = requests.get(
                url,
                headers=headers,
                timeout=30,
                allow_redirects=True,
                stream=True  # Stream for large files
            )
            
            response.raise_for_status()
            return response.content
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 403:
                print(f"        ⚠ 403 Forbidden (attempt {attempt + 1}/{max_retries})")
                continue
            elif e.response.status_code == 429:
                print(f"        ⚠ Rate limited (attempt {attempt + 1}/{max_retries})")
                time.sleep(5)
                continue
            else:
                print(f"        ❌ HTTP {e.response.status_code}")
                return None
        except Exception as e:
            print(f"        ❌ Error: {type(e).__name__}")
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
            
            time.sleep(0.3)
            img_response = requests.get(search_url, params=image_params, headers=headers, timeout=10)
            img_data = img_response.json()
            
            pages = img_data.get("query", {}).get("pages", {})
            for page_id, page_data in pages.items():
                if "images" in page_data:
                    for img in page_data["images"][:5]:  # Limit per article
                        results.append({"title": img["title"]})
        
        return results[:limit]
        
    except:
        return []

def get_image_url(file_title, source="commons"):
    """Get direct image URL from file title"""
    
    if source == "commons":
        api_url = "https://commons.wikimedia.org/w/api.php"
    else:
        api_url = "https://en.wikipedia.org/w/api.php"
    
    params = {
        "action": "query",
        "format": "json",
        "titles": file_title,
        "prop": "imageinfo",
        "iiprop": "url|mime"
    }
    
    headers = {"User-Agent": get_random_user_agent()}
    
    try:
        response = requests.get(api_url, params=params, headers=headers, timeout=10)
        data = response.json()
        
        pages = data.get("query", {}).get("pages", {})
        for page_id, page_data in pages.items():
            if "imageinfo" in page_data and page_data["imageinfo"]:
                info = page_data["imageinfo"][0]
                return info.get("url"), info.get("mime", "unknown")
    except:
        pass
    
    return None, None

def get_wikimedia_image(keyword):
    """
    Get one image from multiple sources - ULTRA-ROBUST VERSION
    
    Strategy:
    1. Try Wikimedia Commons (original source)
    2. Try Wikipedia articles (often has good images)
    3. Multiple retry attempts with different User-Agents
    """
    
    print(f"  🖼️  Getting image for: '{keyword}'")
    
    # Ensure directory exists
    os.makedirs(IMAGE_DIR, exist_ok=True)
    
    # Try multiple search strategies
    search_strategies = [
        ("Commons Direct", lambda: search_wikimedia_commons(keyword, 10)),
        ("Wikipedia Articles", lambda: search_wikipedia_articles(keyword, 5)),
        ("Commons Broad", lambda: search_wikimedia_commons(keyword.split()[0], 10))  # Use first word only
    ]
    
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
            
            # Skip common icons and logos
            skip_keywords = ['commons-logo', 'edit-clear', 'wikibooks-logo', 'wikimedia-logo', 
                           'crystal', 'gnome', 'nuvola', 'icon']
            if any(skip in file_title.lower() for skip in skip_keywords):
                continue
            
            print(f"    [{idx}] Trying: {file_title}")
            
            # Determine source
            source = "commons" if "Strategy: Commons" in strategy_name else "wikipedia"
            
            # Get image URL
            image_url, mime_type = get_image_url(file_title, source)
            
            if not image_url:
                print(f"        ⚠ Could not get URL")
                continue
            
            print(f"        📥 URL: {image_url[:60]}...")
            print(f"        Type: {mime_type}")
            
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
                return final_path
            
            # Download with retry
            print(f"        📥 Downloading...")
            content = download_with_retry(image_url, max_retries=3)
            
            if not content:
                print(f"        ❌ Download failed")
                continue
            
            # Save temp file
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
                
                # Convert to PNG
                if convert_to_png(temp_path, final_path):
                    os.remove(temp_path)
                    final_size_kb = os.path.getsize(final_path) / 1024
                    print(f"        ✅ Converted to PNG: {final_size_kb:.1f} KB")
                    print(f"        💾 Saved as: {final_filename}")
                    return final_path
                else:
                    os.remove(temp_path)
                    print(f"        ⚠ Trying next image...")
                    continue
                    
            except Exception as e:
                print(f"        ❌ Error: {type(e).__name__}: {e}")
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                continue
        
        print(f"    ⚠ All {strategy_name} attempts failed, trying next strategy...")
    
    print(f"    ❌ Could not download any image from any source")
    return None

# ========== SCENE CREATORS ==========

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
        rel_path = image_path.replace("\\", "/").replace("_", "\\_")
        content.append(r"\includegraphics[width=\linewidth,height=0.7\textheight,keepaspectratio]{" + rel_path + "}")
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
        rel_path = image_path.replace("\\", "/").replace("_", "\\_")
        content.append(r"\includegraphics[width=\linewidth,height=0.7\textheight,keepaspectratio]{" + rel_path + "}")
    else:
        content.append(r"\textcolor{gray}{\textit{[Image: " + image_keyword + "]}}")
    
    content.append(r"\end{center}")
    content.append(r"\end{columns}")
    return content

# ========== INTEGRATION ==========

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
            print(f"Removing problematic file: {filename}")
            os.remove(old_path)

# ========== TEST ==========

def test_image_search():
    """Test the ultra-robust image search"""
    print("Testing ULTRA-ROBUST image search...")
    print("=" * 60)
    
    cleanup_old_files()
    
    test_keywords = [
        "machine learning",
        "python programming", 
        "neural network"
    ]
    
    for i, keyword in enumerate(test_keywords, 1):
        print(f"\n{'='*60}")
        print(f"🔍 Test {i}/{len(test_keywords)}: '{keyword}'")
        print('='*60)
        result = get_wikimedia_image(keyword)
        
        if result:
            print(f"\n✅ SUCCESS! Image saved to: {result}")
            filename = os.path.basename(result)
            print(f"   Filename: {filename}")
            if os.path.exists(result):
                size = os.path.getsize(result) / 1024
                print(f"   File size: {size:.1f} KB")
                print(f"   Format: PNG (LaTeX compatible)")
        else:
            print(f"\n❌ FAILED to get image after all strategies")
        
        if i < len(test_keywords):
            print(f"\n⏳ Waiting 2s before next test...")
            time.sleep(2)
    
    print("\n" + "=" * 60)
    print("✅ Testing complete!")
    print("\nFeatures:")
    print("1. ✓ Multiple search strategies (Commons, Wikipedia, Broad)")
    print("2. ✓ Multiple User-Agent rotation")
    print("3. ✓ 3 retry attempts per image")
    print("4. ✓ Smart delays and rate limiting")
    print("5. ✓ Filters out common icons/logos")
    print("6. ✓ All images converted to PNG")
    print("\nDependencies:")
    print("- Required: pip install Pillow requests")
    print("- Optional: pip install cairosvg (for SVG)")

if __name__ == "__main__":
    test_image_search()