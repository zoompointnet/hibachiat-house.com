"""Convert a source photo into resized WebP files in assets/img/.

Usage: python3 tools/optimize_images.py <src_file> <name> [widths...]
Example: python3 tools/optimize_images.py ~/Desktop/party.jpg backyard-night 1400 800
Writes assets/img/<name>-<width>.webp for each width (never upscales).
"""
import sys, os
from PIL import Image, ImageOps
src, name = sys.argv[1], sys.argv[2]
widths = [int(w) for w in sys.argv[3:]] or [1400, 800]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'img')
os.makedirs(out, exist_ok=True)
im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
for w in widths:
    r = im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    p = os.path.join(out, f'{name}-{w}.webp')
    r.save(p, 'WEBP', quality=78, method=6)
    print(p, r.size, os.path.getsize(p) // 1024, 'KB')
