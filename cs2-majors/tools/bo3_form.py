"""Each team's map record over the last three months: before the Major started, and up to today.

Usage:   python3 bo3_form.py <major-dir> [--days 90] [--cache DIR]
Example: python3 bo3_form.py cs2-majors/2026-singapore

For every team in <major-dir>/major.json it reads the team's finished matches on bo3.gg (all events, this Major
included) and writes <major-dir>/data/team_form.json:
  "pre"  window: the <days> days before the Major's first stage starts (what was known before the event)
  "cur"  window: the <days> days up to today (current form, this Major's maps included)
  teams: {Major team name: {"pre": {"maps": {map: [won, lost]}, "all": [won, lost], "matches": n}, "cur": {...}}}
Map pool win rates in summaries use these windows; player stats stay this-Major-only (major_data.py).
Team histories are cached under --cache (default ~/.cache/cs2-majors/<folder>/history); delete them to refresh.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date, timedelta

API = 'https://api.bo3.gg/api/v1'
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'


def get(path, params=None):
    url = API + path + ('?' + urllib.parse.urlencode(params) if params else '')
    err = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:  # network hiccup or rate limit: back off and retry
            err = e
            time.sleep(2 * (attempt + 1))
    raise err


def record(rows, tid, since, until):
    rec, seen = defaultdict(lambda: [0, 0]), set()
    for x in rows:
        day = x['start_date'][:10]
        if x['id'] in seen or not (since <= day < until):
            continue
        seen.add(x['id'])
        for g in x.get('games') or []:
            if g.get('status') != 'finished' or not g.get('map_name'):
                continue
            won = (g.get('winner_team_clan') or {}).get('team_id') == tid
            lost = (g.get('loser_team_clan') or {}).get('team_id') == tid
            if won or lost:
                rec[g['map_name'].replace('de_', '').capitalize()][0 if won else 1] += 1
    return {'maps': dict(sorted(rec.items())), 'all': [sum(v[0] for v in rec.values()), sum(v[1] for v in rec.values())],
            'matches': len(seen)}


def main():
    major_dir = sys.argv[1].rstrip('/')
    major = json.load(open(os.path.join(major_dir, 'major.json')))
    days = int(sys.argv[sys.argv.index('--days') + 1]) if '--days' in sys.argv else 90
    cache = sys.argv[sys.argv.index('--cache') + 1] if '--cache' in sys.argv else \
        os.path.join(os.path.expanduser('~'), '.cache', 'cs2-majors', major['folder'])
    hist_dir = os.path.join(cache, 'history')
    os.makedirs(hist_dir, exist_ok=True)
    start = major['stages'][0]['dates'][:10]
    today = date.today()
    windows = {'pre': ((date.fromisoformat(start) - timedelta(days=days)).isoformat(), start),
               'cur': ((today - timedelta(days=days)).isoformat(), (today + timedelta(days=1)).isoformat())}

    teams = {}
    for code, t in major['teams'].items():
        tid = None
        for name in t['bo3'] + [t['name']]:
            res = get('/teams', {'filter[teams.name][eq]': name}).get('results') or []
            time.sleep(0.3)
            if res:
                tid = res[0]['id']
                break
        if not tid:
            print('not found on bo3.gg:', t['name'])
            continue
        path = os.path.join(hist_dir, f'{tid}.json')
        if os.path.exists(path):
            rows = json.load(open(path))
        else:
            rows = []
            for key in ('team1_id', 'team2_id'):
                rows += get('/matches', {'page[offset]': 0, 'page[limit]': 100, 'sort': '-start_date',
                                         'filter[matches.status][eq]': 'finished', f'filter[matches.{key}][eq]': tid,
                                         'with': 'teams,games'}).get('results', [])
                time.sleep(0.6)
            json.dump(rows, open(path, 'w'))
        teams[t['name']] = {w: record(rows, tid, a, b) for w, (a, b) in windows.items()}
        cur = teams[t['name']]['cur']['all']
        print(f"{t['name']:<18} cur {cur[0]}-{cur[1]}  pre {teams[t['name']]['pre']['all'][0]}-{teams[t['name']]['pre']['all'][1]}")
    out = {'pre': {'since': windows['pre'][0], 'until': windows['pre'][1], 'note': 'until = first day of the Major, not included'},
           'cur': {'since': windows['cur'][0], 'until': today.isoformat()}, 'source': 'bo3.gg', 'teams': teams}
    json.dump(out, open(os.path.join(major_dir, 'data', 'team_form.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(teams), 'teams ->', os.path.join(major_dir, 'data', 'team_form.json'))


if __name__ == '__main__':
    main()
