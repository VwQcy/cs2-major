"""Recent form before a stage starts: each team's map wins and losses in its matches before that date.

Usage:   python3 bo3_form.py <bo3.gg tournament slug> <out-dir> [--days 90]
Example: python3 bo3_form.py pgl-major-singapore-2026-stage-2 /tmp/form-s2

This is a prediction input only. It reads matches from other events, so its output stays in a
scratch folder: never copy it into a Major's data folder or quote it in a stage summary, which use
that Major's own matches only (major_data.py).

Teams are the ones listed in the tournament's matches on bo3.gg (finished or upcoming).
Writes into out-dir (cached files are reused; delete them to refresh):
  history/<team slug>.json   each team's latest finished matches with maps (bo3.gg raw)
  form.json                  {team: {"maps": {map: [won, lost]}, "all": [won, lost], "matches": n}}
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


def main():
    slug, out = sys.argv[1], sys.argv[2]
    days = int(sys.argv[sys.argv.index('--days') + 1]) if '--days' in sys.argv else 90
    os.makedirs(os.path.join(out, 'history'), exist_ok=True)
    tour = get('/tournaments', {'filter[tournaments.slug][eq]': slug})['results'][0]
    start = tour['start_date'][:10]
    since = (date.fromisoformat(start) - timedelta(days=days)).isoformat()
    matches = get('/matches', {'page[offset]': 0, 'page[limit]': 100, 'sort': 'start_date',
                               'filter[matches.tournament_id][eq]': tour['id'], 'with': 'teams'})['results']
    teams = {}
    for m in matches:
        for side in ('team1', 'team2'):
            if m.get(side):
                teams[m[side]['id']] = m[side]
    print(f"{tour['name']}: {len(teams)} teams, form window {since} .. {start} (before the stage starts)")

    form = {}
    for tid, t in teams.items():
        path = os.path.join(out, 'history', f"{t['slug']}.json")
        if os.path.exists(path):
            with open(path) as f:
                rows = json.load(f)
        else:
            rows = []
            for key in ('team1_id', 'team2_id'):
                rows += get('/matches', {'page[offset]': 0, 'page[limit]': 100, 'sort': '-start_date',
                                         'filter[matches.status][eq]': 'finished', f'filter[matches.{key}][eq]': tid,
                                         'with': 'teams,games,tournament'}).get('results', [])
                time.sleep(0.7)
            with open(path, 'w') as f:
                json.dump(rows, f)
        rec, seen = defaultdict(lambda: [0, 0]), set()
        for x in rows:
            day = x['start_date'][:10]
            if x['id'] in seen or not (since <= day < start):
                continue
            seen.add(x['id'])
            for g in x.get('games') or []:
                if g.get('status') != 'finished' or not g.get('map_name'):
                    continue
                won = (g.get('winner_team_clan') or {}).get('team_id') == tid
                lost = (g.get('loser_team_clan') or {}).get('team_id') == tid
                if won or lost:
                    rec[g['map_name'].replace('de_', '').capitalize()][0 if won else 1] += 1
        w, l = sum(v[0] for v in rec.values()), sum(v[1] for v in rec.values())
        form[t['name']] = {'maps': dict(sorted(rec.items())), 'all': [w, l], 'matches': len(seen)}
    with open(os.path.join(out, 'form.json'), 'w') as f:
        json.dump(form, f, ensure_ascii=False, indent=1)
    for name, r in sorted(form.items(), key=lambda kv: -kv[1]['all'][0] / max(1, sum(kv[1]['all']))):
        w, l = r['all']
        print(f"{name:22s} {w}-{l} ({100 * w / max(1, w + l):.0f}%)  " + '  '.join(f'{k} {a}-{b}' for k, (a, b) in r['maps'].items()))


if __name__ == '__main__':
    main()
