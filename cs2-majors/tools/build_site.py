#!/usr/bin/env python3
"""Build the self-hosted event library site (site/ at the repo root).

    python3 cs2-majors/tools/build_site.py [site_dir]

What it does:
  1. copies every cs2-majors/<folder>/icons/* into site/img/<folder>/
     (team logos, map thumbnails, player sprites; the page refers to img/<folder>/<file>)
  2. writes site/data/data.js from site/data/sources.json and the data files it names,
     so index.html also works when opened straight from disk (file://, where fetch() is blocked)
  3. checks that every img/, data/, css/ and js/ path in index.html exists and that
     every dataset's file is valid JSON

The page itself is site/index.html (CS2 look + drawing scripts); js/dash.js is the small runtime
that replaced the Claude artifact runtime.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAJORS = ROOT / 'cs2-majors'


def copy_icons(site: Path) -> int:
    n = 0
    for icons in sorted(MAJORS.glob('*/icons')):
        dest = site / 'img' / icons.parent.name
        dest.mkdir(parents=True, exist_ok=True)
        for f in sorted(icons.iterdir()):
            if f.is_file():
                t = dest / f.name
                if not t.exists() or t.read_bytes() != f.read_bytes():
                    shutil.copyfile(f, t)
                n += 1
    return n


def write_data_js(site: Path) -> list:
    data = site / 'data'
    sources = json.loads((data / 'sources.json').read_text(encoding='utf-8'))
    files = {}
    for sid, s in sources.items():
        name = s['file']
        if name not in files:
            files[name] = json.loads((data / name).read_text(encoding='utf-8'))
    js = ('// 由 cs2-majors/tools/build_site.py 生成，不要手改：改 sources.json 和数据文件后重新运行。\n'
          '// 让 index.html 直接双击打开（file://）也能读到数据。\n'
          'window.DASH_SOURCES = ' + json.dumps(sources, ensure_ascii=False, separators=(',', ':')) + ';\n'
          'window.DASH_FILES = ' + json.dumps(files, ensure_ascii=False, separators=(',', ':')) + ';\n')
    (data / 'data.js').write_text(js, encoding='utf-8')
    return sorted(files)


def check_refs(site: Path) -> list:
    html = (site / 'index.html').read_text(encoding='utf-8')
    refs = set(re.findall(r'''["'(]((?:img|data|css|js)/[^"')\s]+)''', html))
    missing = sorted(r for r in refs if not (site / r).exists())
    if '/_blob/' in html:
        missing.append('index.html 里还有 /_blob/ 地址（Claude 网页的上传文件），要换成 img/ 路径')
    return missing


def main():
    site = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'site'
    n = copy_icons(site)
    names = write_data_js(site)
    missing = check_refs(site)
    print(f'{n} icons -> {site / "img"}; data.js <- {", ".join(names)}')
    if missing:
        print('missing:', *missing, sep='\n  ')
        sys.exit(1)
    print('ok: every img/, data/, css/, js/ path in index.html exists')


if __name__ == '__main__':
    main()
