"""Player photos for one Major: download each player's bo3.gg profile photo and build one face sprite.

Usage:   python3 player_photos.py <major-dir> [--cache DIR]
Example: python3 player_photos.py cs2-majors/2026-singapore

Run major_data.py first. Reads <major-dir>/data/players.json (image_url) and writes
  <major-dir>/icons/players_sprite.webp   64x80 face tiles, 12 per row, players sorted by slug
  <major-dir>/data/players_sprite.json    {"cols", "tw", "th", "rows", "index": {slug: n}}
Tile n is at column n % cols, row n // cols. Photos are cached under --cache/photos
(default ~/.cache/cs2-majors/<folder>/photos).

The photos are bo3.gg profile portraits (white-background cutouts). bo3.gg does not say when or
where each was taken, so they are not guaranteed to be this Major's official photoshoot.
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
TW, TH, COLS = 64, 80, 12


def get(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:  # rate limit or hiccup: wait and retry
            time.sleep(3 * (attempt + 1))
    raise RuntimeError('download failed: ' + url)


def face(im):
    """Crop head and shoulders from a transparent cutout: centre on the top of the silhouette."""
    a = im.split()[3]
    x0, y0, x1, y1 = a.getbbox() or (0, 0, im.width, im.height)
    top = a.crop((x0, y0, x1, y0 + max(1, int((y1 - y0) * 0.18)))).getbbox()
    cx = x0 + ((top[0] + top[2]) / 2 if top else (x1 - x0) / 2)
    w = (x1 - x0) * 0.66
    h = w * TH / TW
    box = (int(cx - w / 2), int(y0 - h * 0.04), int(cx + w / 2), int(y0 - h * 0.04 + h))
    tile = Image.new('RGBA', (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    tile.paste(im.crop((max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3]))),
               (max(0, -box[0]), max(0, -box[1])))
    return tile.resize((TW, TH), Image.LANCZOS)


def main():
    major_dir = sys.argv[1].rstrip('/')
    with open(os.path.join(major_dir, 'major.json')) as f:
        folder = json.load(f)['folder']
    cache = sys.argv[sys.argv.index('--cache') + 1] if '--cache' in sys.argv else \
        os.path.join(os.path.expanduser('~'), '.cache', 'cs2-majors', folder)
    photos = os.path.join(cache, 'photos')
    os.makedirs(photos, exist_ok=True)
    with open(os.path.join(major_dir, 'data', 'players.json')) as f:
        players = sorted(json.load(f), key=lambda p: p['slug'])
    rows = (len(players) + COLS - 1) // COLS
    sheet = Image.new('RGBA', (TW * COLS, TH * rows), (0, 0, 0, 0))
    index, missing = {}, []
    for i, p in enumerate(players):
        path = os.path.join(photos, p['slug'] + '.webp')
        if not os.path.exists(path):
            if not p.get('image_url'):
                missing.append(p['player'])
                continue
            with open(path, 'wb') as f:
                f.write(get(p['image_url']))
            time.sleep(0.3)
        tile = face(Image.open(path).convert('RGBA'))
        sheet.paste(tile, ((i % COLS) * TW, (i // COLS) * TH), tile)
        index[p['slug']] = i
    out = os.path.join(major_dir, 'icons', 'players_sprite.webp')
    sheet.save(out, 'WEBP', quality=82, method=6)
    with open(os.path.join(major_dir, 'data', 'players_sprite.json'), 'w') as f:
        json.dump({'cols': COLS, 'tw': TW, 'th': TH, 'rows': rows, 'index': index}, f)
    print(f'{len(index)} faces -> {out} ({os.path.getsize(out)} bytes)' + (f'; no photo: {", ".join(missing)}' if missing else ''))


if __name__ == '__main__':
    main()
