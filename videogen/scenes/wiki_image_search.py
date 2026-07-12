'''
wiki_image_search.py — Wikipedia fuzzy image search engine
=========================================================
- Search Wikipedia for images by keyword using the API
- Extract all image formats from a wiki page (PNG, JPG, WebP, GIF, TIFF)
- Auto-convert non-PDF-safe formats (WebP, GIF, TIFF) to PNG using Pillow
- Cache everything to temp_video_assets/img_cache/
'''
import os, re, json, hashlib, urllib.request, urllib.parse, time, random
from typing import Optional, List

_IMG_CACHE = os.path.join(os.path.dirname(__file__), '..', 'temp_video_assets', 'img_cache')
_PDF_SAFE  = {'.png', '.jpg', '.jpeg'}
_SUPPORTED = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.tiff', '.tif', '.bmp'}

_USER_AGENTS = [
    # Chrome Windows
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    # Chrome macOS
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    # Chrome Linux
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    # Firefox
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:121.0) Gecko/20100101 Firefox/121.0',
    'Mozilla/5.0 (X11; Linux x86_64; rv:122.0) Gecko/20100101 Firefox/122.0',
    # Safari
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
    # Mobile
    'Mozilla/5.0 (iPhone; CPU iPhone OS 17_3 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Mobile Safari/537.36',
    # Bot-friendly (Wikipedia respects these)
    'EduVideoBot/2.0 (Educational video generation; contact@example.com)',
]

# --- Low-level download helper --------------------------------------------

def _download(url: str, dest: str, referer='https://en.wikipedia.org/') -> bool:
    '''Download URL → dest, returns True on success. Retries with backoff on 429.'''
    for attempt in range(3):
        try:
            # Mimic human delay — longer on retries
            time.sleep(random.uniform(0.8, 2.0) + attempt * 2.0)
            
            req = urllib.request.Request(url, headers={
                'User-Agent': random.choice(_USER_AGENTS),
                'Referer': referer,
                'Accept-Language': 'en-US,en;q=0.9',
            })
            with urllib.request.urlopen(req, timeout=15) as r:
                data = r.read()
            with open(dest, 'wb') as f:
                f.write(data)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = (attempt + 1) * 5
                print(f'  Rate limited, waiting {wait}s...')
                time.sleep(wait)
                continue
            print(f'  Download failed ({url[:60]}): {e}')
            return False
        except Exception as e:
            print(f'  Download failed ({url[:60]}): {e}')
            return False
    return False

# --- Format conversion helper ---------------------------------------------

def _to_png(src: str) -> Optional[str]:
    '''
    Convert a non-PDF-safe image (WebP, GIF, TIFF, BMP) to PNG using Pillow.
    Returns path to the PNG file, or None if Pillow not available.
    '''
    try:
        from PIL import Image
        png_path = os.path.splitext(src)[0] + '_converted.png'
        if os.path.exists(png_path):
            return png_path
        with Image.open(src) as img:
            img.convert('RGB').save(png_path, 'PNG')
        print(f'  ✓ Converted to PNG: {os.path.basename(png_path)}')
        return png_path
    except ImportError:
        print('  ⚠️  Pillow not installed — cannot convert image format. Run: pip install Pillow')
        return None
    except Exception as e:
        print(f'  ⚠️  Conversion failed: {e}')
        return None

# --- Wikimedia direct URL fixer -------------------------------------------

def _wikimedia_direct(url: str) -> str:
    '''Strip /thumb/ from Wikimedia URL to get full-size original.'''
    m = re.search(
        r'(https?://upload\.wikimedia\.org/[^/]+/[^/]+)/thumb/([a-f0-9]/[a-f0-9]{2}/.+?)/\d+px-.+',
        url
    )
    if m:
        return f'{m.group(1)}/{m.group(2)}'
    return url

# --- Core image resolver (used by timeline_horizontal) --------------------

def resolve_image(img_src: str) -> Optional[str]:
    '''
    Accepts local path, any http/https URL, or Wikimedia thumbnail URL.
    Returns a PDF-safe local path (PNG or JPEG) or None (silently — no placeholder).
    '''
    if not img_src:
        return None

    os.makedirs(_IMG_CACHE, exist_ok=True)

    if img_src.startswith('http://') or img_src.startswith('https://'):
        # Build candidate list: direct Wikimedia URL first, then original
        candidates = []
        if 'wikimedia.org' in img_src or 'wikipedia.org' in img_src:
            direct = _wikimedia_direct(img_src)
            if direct != img_src:
                candidates.append(direct)
        candidates.append(img_src)

        for url in candidates:
            raw_ext = os.path.splitext(url.split('?')[0])[1].lower() or '.png'
            if raw_ext in ('.svg', '.svgz'):
                # SVGs cannot be embedded in pdflatex — skip silently
                return None
            fname = hashlib.md5(url.encode()).hexdigest() + raw_ext
            local = os.path.join(_IMG_CACHE, fname)

            if not os.path.exists(local):
                if not _download(url, local):
                    continue  # try next candidate

            print(f'  ✓ Image ready: {os.path.basename(local)}')

            # Convert to PDF-safe format if needed
            if raw_ext not in _PDF_SAFE:
                converted = _to_png(local)
                return converted  # may be None if Pillow missing
            return local

        return None  # all candidates failed — silently

    if os.path.exists(img_src):
        ext = os.path.splitext(img_src)[1].lower()
        if ext not in _PDF_SAFE:
            return _to_png(img_src)
        return img_src
    return None

# --- Wikipedia fuzzy image search ----------------------------------------

def _api_get(url, max_retries=3):
    '''Make an API GET request with retry on 429. Returns parsed JSON or None.'''
    for attempt in range(max_retries):
        try:
            time.sleep(random.uniform(0.5, 1.5) + attempt * 1.5)
            req = urllib.request.Request(url, headers={'User-Agent': random.choice(_USER_AGENTS)})
            with urllib.request.urlopen(req, timeout=10) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = (attempt + 1) * 5
                print(f'  Rate limited, waiting {wait}s...')
                time.sleep(wait)
                continue
            return None
        except Exception:
            return None
    return None

def search_wiki_image(keyword: str, lang: str = 'en', max_results: int = 5) -> Optional[str]:
    '''
    Fuzzy-search Wikipedia for images related to a keyword.
    Strategy:
      1. Search for best matching Wikipedia page
      2. Extract all images from that page via the API
      3. Score by filename similarity to the keyword
      4. Download the best matching PDF-safe image and return its local path
    Returns local path of the best image or None.
    '''
    os.makedirs(_IMG_CACHE, exist_ok=True)
    kw_clean = keyword.strip().lower()

    # ── Step 1: Find the best Wikipedia page ──────────────────────────
    search_url = (
        f'https://{lang}.wikipedia.org/w/api.php?action=query&list=search'
        f'&srsearch={urllib.parse.quote(keyword)}&srlimit=10&format=json'
    )
    results = _api_get(search_url)
    if not results:
        print(f'  Wiki search failed for: {keyword}')
        return None
    pages = results.get('query', {}).get('search', [])
    if not pages:
        print(f'  No Wikipedia page found for: {keyword}')
        return None
    
    candidate_titles = [p['title'] for p in pages[:3]]
    print(f'  Wiki search "{keyword}" -> pages: {candidate_titles}')

    for page_title in candidate_titles:
        # ── Step 2: Get thumbnail image from the page's pageimages ────────
        thumb_url = (
            f'https://{lang}.wikipedia.org/w/api.php?action=query&prop=pageimages'
            f'&pithumbsize=1024&format=json&titles={urllib.parse.quote(page_title)}'
        )
        pdata = _api_get(thumb_url)
        if pdata:
            page_data = list(pdata.get('query', {}).get('pages', {}).values())[0]
            thumb_src = page_data.get('thumbnail', {}).get('source', '')
            if thumb_src:
                result = resolve_image(thumb_src)
                if result:
                    return result

        # ── Step 3: Fallback — get all images on the page, score by name ──
        images_url = (
            f'https://{lang}.wikipedia.org/w/api.php?action=query&prop=images'
            f'&imlimit=50&format=json&titles={urllib.parse.quote(page_title)}'
        )
        idata = _api_get(images_url)
        if not idata:
            continue

        p_pages = idata.get('query', {}).get('pages', {}).values()
        all_imgs = []
        for pg in p_pages:
            all_imgs.extend(pg.get('images', []))

        def score(img_title: str) -> int:
            name = img_title.lower().replace('file:', '').replace('_', ' ')
            return sum(w in name for w in kw_clean.split())

        scored = sorted(all_imgs, key=lambda i: score(i['title']), reverse=True)

        for img in scored[:max_results]:
            img_title = img['title'].replace('File:', '').replace(' ', '_')
            ext = os.path.splitext(img_title)[1].lower()
            if ext in ('.svg', '.svgz', '.ogg', '.ogv', '.webm', '.pdf'):
                continue
            info_url = (
                f'https://{lang}.wikipedia.org/w/api.php?action=query&prop=imageinfo'
                f'&iiprop=url&format=json&titles=File:{urllib.parse.quote(img_title)}'
            )
            iinfo = _api_get(info_url)
            if not iinfo:
                continue
            for pg in iinfo.get('query', {}).get('pages', {}).values():
                direct = pg.get('imageinfo', [{}])[0].get('url', '')
                if direct:
                    result = resolve_image(direct)
                    if result:
                        print(f'  Found image via fuzzy search: {img_title}')
                        return result

    print(f'  No usable image found for: {keyword}')
    return None
