"""Read the team logo in every cell of a "作业一览图" (expert pick'em overview image).

Layout assumed (same as the Singapore 2026 images): two panels (名单 A / 名单 B) side by side,
each row = one expert with 10 logo cells: 2 x 3-0, 6 x 3-1/3-2, 2 x 0-3.

Usage:
  python3 read_pickem_grid.py IMAGE TEMPLATES.json OUT.json [--rows-a N] [--rows-b N]

TEMPLATES.json maps each team to one reference cell you have checked by eye:
  {"NIP": ["A", 1, 1], "Liquid": ["A", 1, 2], ...}   # panel, row (1-based), cell (1-10)

Every cell is matched against all reference logos (background-normalised, +/-3px shift search).
"margin" = second-best error / best error; anything below ~1.8 deserves a manual look.
Always compare the printed rows with the image before using the result.
"""
import json
import sys

import numpy as np
from PIL import Image

R = 36  # half crop size in px (logos are ~60px at this resolution)
S = 3   # shift search radius


def runs(mask, minlen):
    out, start = [], None
    for i, v in enumerate(mask):
        if v and start is None:
            start = i
        if not v and start is not None:
            if i - start >= minlen:
                out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(mask) - 1))
    return out


def ink_mask(im):
    mx, mn = im.max(2), im.min(2)
    return ((mx - mn) > 45) | (im.mean(2) < 170)


def detect_columns(ink, y0, y1):
    prof = ink[y0:y1].sum(0)
    cols = [((a + b) // 2, b - a + 1) for a, b in runs(prof > (y1 - y0) * 0.08, 5)]
    cand = [c for c, w in cols if 50 <= w <= 70]  # logo-sized columns
    # logo cells sit in chains of 10 with a 75-115px pitch; avatars and coins do not
    chains, cur = [], []
    for c in cand:
        if cur and 75 <= c - cur[-1] <= 115:
            cur.append(c)
        else:
            if len(cur) >= 10:
                chains.append(cur[:10])
            cur = [c]
    if len(cur) >= 10:
        chains.append(cur[:10])
    if len(chains) < 2:
        raise SystemExit(f"found {len(chains)} panels of 10 logo columns, expected 2")
    return chains[0], chains[1]


def detect_rows(ink, cols, y0, y1):
    prof = np.zeros(ink.shape[0])
    for c in cols:
        prof += ink[:, c - 25:c + 25].sum(1)
    return [(a + b) // 2 + y0 for a, b in runs(prof[y0:y1] > len(cols) * 50 * 0.05, 8)]


def norm(crop):
    ring = np.concatenate([crop[:3].reshape(-1, 3), crop[-3:].reshape(-1, 3),
                           crop[:, :3].reshape(-1, 3), crop[:, -3:].reshape(-1, 3)])
    bg = np.median(ring, 0)
    d = np.sqrt(((crop - bg) ** 2).sum(2))
    w = np.clip((d - 12) / 50, 0, 1)[..., None]
    return crop * w + 255 * (1 - w)


def main():
    img_path, tpl_path, out_path = sys.argv[1:4]
    im = np.array(Image.open(img_path).convert('RGB')).astype(np.float32)
    H = im.shape[0]
    ink = ink_mask(im)
    cols_a, cols_b = detect_columns(ink, 380, H - 250)
    rows_a = detect_rows(ink, cols_a, 380, H - 200)
    rows_b = detect_rows(ink, cols_b, 380, H - 200)
    if '--rows-a' in sys.argv:
        rows_a = rows_a[:int(sys.argv[sys.argv.index('--rows-a') + 1])]
    if '--rows-b' in sys.argv:
        rows_b = rows_b[:int(sys.argv[sys.argv.index('--rows-b') + 1])]
    grid = {'A': (cols_a, rows_a), 'B': (cols_b, rows_b)}

    def cell(panel, r, c):
        cols, rows = grid[panel]
        cx, cy = cols[c], rows[r]
        return norm(im[cy - R:cy + R, cx - R:cx + R])

    tpl = {t: cell(p, r - 1, c - 1)[S:-S, S:-S] for t, (p, r, c) in json.load(open(tpl_path)).items()}
    out = []
    for panel in ('A', 'B'):
        for r in range(len(grid[panel][1])):
            picks, margins = [], []
            for c in range(10):
                cc = cell(panel, r, c)
                scores = {}
                for t, tp in tpl.items():
                    h, w, _ = tp.shape
                    scores[t] = min(float(np.mean((cc[dy:dy + h, dx:dx + w] - tp) ** 2))
                                    for dy in range(2 * S + 1) for dx in range(2 * S + 1))
                best = sorted(scores.items(), key=lambda kv: kv[1])
                picks.append(best[0][0])
                margins.append(round(best[1][1] / max(best[0][1], 1.0), 2))
            out.append({'panel': panel, 'row': r + 1, 'picks': picks, 'margins': margins})
            flag = '  CHECK' if min(margins) < 1.8 else ''
            print(panel, r + 1, picks[:2], picks[2:8], picks[8:], flag)
    json.dump(out, open(out_path, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
