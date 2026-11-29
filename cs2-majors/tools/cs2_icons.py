"""Download CS2 team logos (as majors.im shows them) and map thumbnails, saved as small WebP icons.

Usage:
  NODE_PATH=$(npm root -g) node majors_view.js /2026/singapore --logos logos.json
  python3 cs2_icons.py logos.json <out-dir>            # e.g. cs2-majors/2026-singapore/icons

logos.json maps each majors.im team code to the logo URL the page actually displays.
majors.im uses two kinds of logo:
  assets.majors.im/events/cs2/major/<event>/<code>.png   one image for both themes
  majors.im/team-logos/<name>-dark.png / -light.png      separate images for the dark and light theme
Writes team_<code>.webp (96x96, for light backgrounds), plus team_<code>-dark.webp when majors.im
has a dark-theme version, and map_<name>.webp (256x144). Codes lose their dots (bc.g -> team_bcg).
Map thumbnails are in-game screenshots from the public repo ghostcap-gaming/cs2-map-images.
Needs Pillow.
"""
import io
import json
import os
import sys
import time
import urllib.request

from PIL import Image

UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
MAPS = ['de_ancient', 'de_anubis', 'de_cache', 'de_dust2', 'de_inferno', 'de_mirage', 'de_nuke']


def get(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:  # rate limit or hiccup: wait and retry
            time.sleep(5 * (attempt + 1))
    raise RuntimeError('download failed: ' + url)


def save_logo(raw, path):
    im = Image.open(io.BytesIO(raw)).convert('RGBA')
    im = im.crop(im.getbbox() or (0, 0, im.width, im.height))
    im.thumbnail((96, 96), Image.LANCZOS)
    canvas = Image.new('RGBA', (96, 96), (0, 0, 0, 0))
    canvas.paste(im, ((96 - im.width) // 2, (96 - im.height) // 2), im)
    canvas.save(path, 'WEBP', quality=90, method=6)


def main():
    logos_file, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    with open(logos_file) as f:
        logos = json.load(f)
    for code, url in sorted(logos.items()):
        name = 'team_' + code.replace('.', '')
        if '/team-logos/' in url and url.endswith('-dark.png'):
            save_logo(get(url[:-len('-dark.png')] + '-light.png'), os.path.join(out, name + '.webp'))
            save_logo(get(url), os.path.join(out, name + '-dark.webp'))
            print('logo', code, '(light + dark)')
        else:
            save_logo(get(url), os.path.join(out, name + '.webp'))
            print('logo', code)
        time.sleep(0.5)
    for m in MAPS:
        path = os.path.join(out, 'map_' + m[3:] + '.webp')
        if os.path.exists(path):
            continue
        im = Image.open(io.BytesIO(get(f'https://raw.githubusercontent.com/ghostcap-gaming/cs2-map-images/main/cs2/{m}.png'))).convert('RGB')
        w, h = im.size
        tw = int(h * 16 / 9)
        if tw < w:
            im = im.crop(((w - tw) // 2, 0, (w - tw) // 2 + tw, h))
        im.resize((256, 144), Image.LANCZOS).save(path, 'WEBP', quality=78, method=6)
        print('map', m)
        time.sleep(1)


if __name__ == '__main__':
    main()
