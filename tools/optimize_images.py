"""Convert source images to resized WebP into assets/img/. Usage: python3 tools/optimize_images.py <src_dir>"""
import sys, os
from PIL import Image
src = sys.argv[1]; out = os.path.join(os.path.dirname(__file__), '..', 'assets', 'img')
os.makedirs(out, exist_ok=True)
names = {'Volume-eyelash.png':'volume-lashes','classic-eyelash-ezgif.com-jpg-to-png-converter.jpg':'classic-lashes','hybrid-eyelash-extension.webp':'hybrid-lashes','mix-spike-eyelash.jpg':'mix-spike-lashes','BGZ20691-2.jpg':'studio','j9.jpg':'lash-artist-at-work'}
for f in sorted(os.listdir(src)):
    if f.startswith('IMG_'):
        n = 'result-' + f[4:8]
    elif f in names: n = names[f]
    else: continue
    im = Image.open(os.path.join(src, f)).convert('RGB')
    w = 1100 if not n.startswith('result') else 900
    if im.width > w: im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    im.save(os.path.join(out, n + '.webp'), 'WEBP', quality=80, method=6)
    print(n, im.size)
