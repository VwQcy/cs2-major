"""Data for the pinned "赛事信息" page: HLTV team ranking and HLTV Top 20 players, joined with the current Major.

Usage:   python3 info_data.py <info-dir> <current Major dir> [--cache DIR]
Example: python3 info_data.py cs2-majors/info cs2-majors/2026-singapore

hltv.org refuses this environment, so the two HLTV lists are written by hand from what web search can read:
  <info-dir>/hltv_teams.json   {"date", "sources", "teams": [{"rank", "team" (HLTV name), "points"}]}
  <info-dir>/hltv_top20.json   {"list", "sources", "players": [{"rank", "player", "bo3_slug"}], "honorable": [...]}
This script adds what bo3.gg knows and writes <info-dir>/data.json:
  - each ranked team: whether it plays at the current Major (its majors.im code and Major name, from major.json),
    and for other teams a bo3.gg logo saved as <info-dir>/icons/team_<bo3 slug>.webp
  - each listed player: real name, country, current team (bo3.gg), whether that team is at the current Major,
    and a face tile in <info-dir>/icons/top_players_sprite.webp (same layout as player_photos.py)
Photos are bo3.gg profile portraits.
"""
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_photos import COLS, TH, TW, face  # noqa: E402

API = 'https://api.bo3.gg/api/v1'
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'


def fetch(url, missing_ok=False):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 and missing_ok:
                return None
            time.sleep(2 * (attempt + 1))
        except Exception:  # rate limit or hiccup: wait and retry
            time.sleep(2 * (attempt + 1))
    raise RuntimeError('download failed: ' + url)


def api(path, params=None, cache=None):
    if cache and os.path.exists(cache):
        with open(cache) as f:
            return json.load(f)
    raw = fetch(API + path + ('?' + urllib.parse.urlencode(params) if params else ''), missing_ok=True)
    if raw is None:
        return None
    data = json.loads(raw.decode('utf-8'))
    if cache:
        with open(cache, 'w') as f:
            json.dump(data, f)
        time.sleep(0.4)
    return data


def logo(raw, path):
    im = Image.open(io.BytesIO(raw)).convert('RGBA')
    im = im.crop(im.getbbox() or (0, 0, im.width, im.height))
    im.thumbnail((96, 96), Image.LANCZOS)
    canvas = Image.new('RGBA', (96, 96), (0, 0, 0, 0))
    canvas.paste(im, ((96 - im.width) // 2, (96 - im.height) // 2), im)
    canvas.save(path, 'WEBP', quality=90, method=6)


def main():
    info_dir, major_dir = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
    major = json.load(open(os.path.join(major_dir, 'major.json')))
    cache = sys.argv[sys.argv.index('--cache') + 1] if '--cache' in sys.argv else \
        os.path.join(os.path.expanduser('~'), '.cache', 'cs2-majors', 'info')
    os.makedirs(cache, exist_ok=True)
    os.makedirs(os.path.join(info_dir, 'icons'), exist_ok=True)
    hltv = json.load(open(os.path.join(info_dir, 'hltv_teams.json')))
    top = json.load(open(os.path.join(info_dir, 'hltv_top20.json')))

    at_major = {}
    for code, t in major['teams'].items():
        for n in t['bo3'] + [t['name']] + ([t['alias']] if t.get('alias') else []):
            at_major[n.lower()] = (code, t['name'])
    alias = {'natus vincere': 'navi', 'ninjas in pyjamas': 'nip', 'betboom': 'bb team', 'bc.game': 'gosh', '1win': 'the one'}

    teams = []
    for t in hltv['teams']:
        key = t['team'].lower()
        hit = at_major.get(key) or at_major.get(alias.get(key, ''))
        row = dict(t, major_code=hit[0] if hit else None, major_name=hit[1] if hit else None, logo=None)
        if not hit:
            found = api('/teams', {'filter[teams.name][eq]': t['team']}, os.path.join(cache, 'team_' + key.replace(' ', '_') + '.json'))
            res = found.get('results') or []
            if res and res[0].get('image_url'):
                name = 'team_' + res[0]['slug'] + '.webp'
                path = os.path.join(info_dir, 'icons', name)
                if not os.path.exists(path):
                    logo(fetch(res[0]['image_url']), path)
                row['logo'] = name
            else:
                print('no bo3.gg logo for', t['team'])
        teams.append(row)

    people = top['players'] + top['honorable']
    rows = (len(people) + COLS - 1) // COLS
    sheet = Image.new('RGBA', (TW * COLS, TH * rows), (0, 0, 0, 0))
    players = []
    for i, p in enumerate(people):
        d = api('/players/' + p['bo3_slug'], cache=os.path.join(cache, 'player_' + p['bo3_slug'] + '.json'))
        if d is None:  # slug differs on bo3.gg: look the nickname up instead
            found = (api('/players', {'filter[nickname][eq]': p['player']}) or {}).get('results') or []
            d = api('/players/' + found[0]['slug'], cache=os.path.join(cache, 'player_' + p['bo3_slug'] + '.json')) if found else {}
            print('bo3.gg slug for', p['player'], '->', d.get('slug'))
        team = (d.get('team') or {}).get('name')
        hit = at_major.get((team or '').lower()) or at_major.get(alias.get((team or '').lower(), ''))
        photo = os.path.join(cache, 'photo_' + p['bo3_slug'] + '.webp')
        if not os.path.exists(photo) and d.get('image_url'):
            with open(photo, 'wb') as f:
                f.write(fetch(d['image_url']))
        if os.path.exists(photo):
            tile = face(Image.open(photo).convert('RGBA'))
            sheet.paste(tile, ((i % COLS) * TW, (i // COLS) * TH), tile)
        players.append({'rank': p['rank'], 'player': d.get('nickname') or p['player'],
                        'real_name': f"{d.get('first_name') or ''} {d.get('last_name') or ''}".strip(),
                        'country': (d.get('country') or {}).get('code'), 'team': team,
                        'major_code': hit[0] if hit else None, 'major_team': hit[1] if hit else None,
                        'face': i if os.path.exists(photo) else -1, 'honorable': p['rank'] > 20})
    sheet.save(os.path.join(info_dir, 'icons', 'top_players_sprite.webp'), 'WEBP', quality=82, method=6)
    out = {'hltv_teams': teams, 'top_players': players,
           'meta': {'hltv_ranking_date': hltv['date'], 'top_list': top['list'], 'major': major['name'],
                    'sources': hltv['sources'] + top['sources'], 'sprite': {'cols': COLS, 'tw': TW, 'th': TH, 'rows': rows}}}
    with open(os.path.join(info_dir, 'data.json'), 'w') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"{len(teams)} ranked teams ({sum(1 for t in teams if t['major_code'])} at {major['name']}), "
          f"{len(players)} players ({sum(1 for p in players if p['major_code'])} on teams at the Major)")
    for p in players:
        print(f"  #{p['rank']:>2} {p['player']:<10} {p['country'] or '':<3} {p['team'] or '-':<18} {p['major_team'] or ''}")


if __name__ == '__main__':
    main()
