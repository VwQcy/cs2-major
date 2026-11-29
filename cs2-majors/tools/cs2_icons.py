"""Download CS2 team logos (from majors.im) and map thumbnails, saved as small WebP icons.

Usage:
  python3 cs2_icons.py <majors.im event path> <majors.im asset folder> <out-dir> <team-code> [<team-code> ...]
Example:
  python3 cs2_icons.py /2026/singapore 2026-singapore ./icons nip pv hero faze

Team codes are the ones majors_im.py prints (e.g. "nip", "pv", "bc.g").
Logos come from https://assets.majors.im/events/cs2/major/<asset folder>/<code>.png.
Map thumbnails are in-game screenshots from the public repo ghostcap-gaming/cs2-map-images.
Needs Pillow. Writes team_<code>.webp (96x96) and map_<name>.webp (256x144).
"""
import io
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


def main():
    _event, folder, out = sys.argv[1:4]
    codes = sys.argv[4:]
    os.makedirs(out, exist_ok=True)
    for code in codes:
        im = Image.open(io.BytesIO(get(f'https://assets.majors.im/events/cs2/major/{folder}/{code}.png'))).convert('RGBA')
        im = im.crop(im.getbbox() or (0, 0, im.width, im.height))
        im.thumbnail((96, 96), Image.LANCZOS)
        canvas = Image.new('RGBA', (96, 96), (0, 0, 0, 0))
        canvas.paste(im, ((96 - im.width) // 2, (96 - im.height) // 2), im)
        canvas.save(os.path.join(out, 'team_' + code.replace('.', '') + '.webp'), 'WEBP', quality=90, method=6)
        print('logo', code)
    for m in MAPS:
        im = Image.open(io.BytesIO(get(f'https://raw.githubusercontent.com/ghostcap-gaming/cs2-map-images/main/cs2/{m}.png'))).convert('RGB')
        w, h = im.size
        tw = int(h * 16 / 9)
        if tw < w:
            im = im.crop(((w - tw) // 2, 0, (w - tw) // 2 + tw, h))
        im.resize((256, 144), Image.LANCZOS).save(os.path.join(out, 'map_' + m[3:] + '.webp'), 'WEBP', quality=78, method=6)
        print('map', m)
        time.sleep(1)


if __name__ == '__main__':
    main()
