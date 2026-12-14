"""Make web logo files from the client's logo (white background JPG).

Usage: python3 tools/make_logo.py <src_logo.jpg>
Writes assets/img/logo-{160,320,600}.webp, logo-600.png, favicon-32.png,
favicon-192.png, favicon-512.png, apple-touch-icon.png and /favicon.ico.
The white background is removed by flood-filling from the image edges.
"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
img = os.path.join(ROOT, 'assets', 'img')
src = Image.open(sys.argv[1]).convert('RGB')
w, h = src.size

# mark background: flood fill near-white pixels connected to the border
mask_src = src.copy()
KEY = (255, 0, 255)
for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
    if mask_src.getpixel((x, y)) != KEY:
        ImageDraw.floodfill(mask_src, (x, y), KEY, thresh=60)
r, g, b = mask_src.split()
bg = ImageChops.multiply(ImageChops.multiply(r.point(lambda v: 255 if v == 255 else 0), g.point(lambda v: 255 if v == 0 else 0)), b.point(lambda v: 255 if v == 255 else 0))
alpha = ImageChops.invert(bg).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
logo = src.copy(); logo.putalpha(alpha)
logo = logo.crop(alpha.point(lambda v: 255 if v > 20 else 0).getbbox())
side = max(logo.size); sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
sq.paste(logo, ((side - logo.width) // 2, (side - logo.height) // 2), logo)

for s in (160, 320, 600):
    sq.resize((s, s), Image.LANCZOS).save(os.path.join(img, f'logo-{s}.webp'), 'WEBP', quality=88, method=6)
sq.resize((600, 600), Image.LANCZOS).save(os.path.join(img, 'logo-600.png'), optimize=True)

def icon(size, pad=0.04, bgc=None):
    c = Image.new('RGBA', (size, size), bgc or (0, 0, 0, 0)); inner = round(size * (1 - 2 * pad))
    c.paste(sq.resize((inner, inner), Image.LANCZOS), ((size - inner) // 2,) * 2, sq.resize((inner, inner), Image.LANCZOS))
    return c
icon(32, 0).save(os.path.join(img, 'favicon-32.png'))
icon(192).save(os.path.join(img, 'favicon-192.png'))
icon(512).save(os.path.join(img, 'favicon-512.png'))
icon(180, 0.06, (255, 255, 255, 255)).convert('RGB').save(os.path.join(img, 'apple-touch-icon.png'))   # iOS needs opaque
icon(48, 0).save(os.path.join(ROOT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
for f in sorted(os.listdir(img)):
    if f.startswith(('logo', 'favicon', 'apple')): print(f, os.path.getsize(os.path.join(img, f)) // 1024, 'KB')
