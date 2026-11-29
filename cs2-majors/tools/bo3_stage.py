"""Pull a tournament's maps, player stats and each team's recent map record from bo3.gg.

Usage:  python3 bo3_stage.py <tournament-slug> <out-dir> [--since 2026-08-28]
Example: python3 bo3_stage.py pgl-major-singapore-2026-stage-1 /tmp/sg-stage1

Writes into out-dir (cached files are reused; delete them to refresh):
  matches.json          every match of the tournament with teams and maps (bo3.gg raw)
  games/<id>.json       per-map player stats (raw)
  history/<slug>.json   each team's latest matches with maps (raw, both sides)
  players.json          per-player totals over the tournament, plus a classic Rating 1.0
  team_maps.json        per-team map W-L: "pre" = since..tournament start, "cur" = since..now

Rating here is HLTV's classic Rating 1.0 formula applied to bo3.gg's per-map numbers.
It is not HLTV's official Rating 3.0; say so wherever it is shown.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict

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


def cached(path, fetch):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    data = fetch()
    with open(path, 'w') as f:
        json.dump(data, f)
    time.sleep(0.7)
    return data


def rating1(p):
    r, k, d = p['rounds'], p['kills'], p['deaths']
    one = k - 2 * p['k2'] - 3 * p['k3'] - 4 * p['k4'] - 5 * p['k5']
    multi = (one + 4 * p['k2'] + 9 * p['k3'] + 16 * p['k4'] + 25 * p['k5']) / r / 1.277
    return (k / r / 0.679 + 0.7 * (r - d) / r / 0.317 + multi) / 2.7


def main():
    slug, out = sys.argv[1], sys.argv[2]
    since = sys.argv[sys.argv.index('--since') + 1] if '--since' in sys.argv else None
    os.makedirs(os.path.join(out, 'games'), exist_ok=True)
    os.makedirs(os.path.join(out, 'history'), exist_ok=True)
    tour = get('/tournaments', {'filter[tournaments.slug][eq]': slug})['results'][0]
    start = tour['start_date'][:10]
    since = since or start[:4] + '-' + f'{max(1, int(start[5:7]) - 3):02d}' + start[7:10]
    matches = cached(os.path.join(out, 'matches.json'), lambda: get('/matches', {
        'page[offset]': 0, 'page[limit]': 100, 'sort': 'start_date',
        'filter[matches.tournament_id][eq]': tour['id'], 'with': 'teams,games'}))['results']
    print(f"{tour['name']}: {len(matches)} matches, form window {since} .. {start} (pre) / now (cur)")

    # per-map player stats
    rounds_of, players = {}, defaultdict(lambda: defaultdict(float))
    team_name = {}
    for m in matches:
        for side in ('team1', 'team2'):
            team_name[m[side]['id']] = m[side]['name']
        for g in m['games']:
            rounds_of[g['id']] = g['rounds_count']
            rows = cached(os.path.join(out, 'games', f"{g['id']}.json"), lambda gid=g['id']: get(f'/games/{gid}/players_stats'))
            for r in rows:
                key = (r['steam_profile']['player']['nickname'], team_name.get(r['team_clan']['team_id'], r['clan_name']))
                p = players[key]
                p['maps'] += 1
                p['rounds'] += g['rounds_count']
                p['kills'] += r['kills']
                p['deaths'] += r['death']
                p['damage'] += r['damage']
                p['kast_r'] += r['kast'] * g['rounds_count']
                p['fk'] += r['first_kills']
                p['fd'] += r['first_death']
                mk = r.get('multikills') or {}
                for n in ('2', '3', '4', '5'):
                    p['k' + n] += int(mk.get(n) or 0)
    table = []
    for (nick, team), p in players.items():
        table.append({'player': nick, 'team': team, 'maps': int(p['maps']), 'rounds': int(p['rounds']),
                      'kills': int(p['kills']), 'deaths': int(p['deaths']), 'kd': round(p['kills'] / max(p['deaths'], 1), 2),
                      'adr': round(p['damage'] / p['rounds'], 1), 'kast': round(100 * p['kast_r'] / p['rounds'], 1),
                      'opening_diff': int(p['fk'] - p['fd']), 'rating': round(rating1(p), 2)})
    table.sort(key=lambda x: -x['rating'])
    with open(os.path.join(out, 'players.json'), 'w') as f:
        json.dump(table, f, ensure_ascii=False, indent=1)

    # each team's recent map record
    team_maps = {}
    for m in matches:
        for side in ('team1', 'team2'):
            t = m[side]
            if t['name'] in team_maps:
                continue

            def fetch(tid=t['id'], slug_=t['slug']):
                rows = []
                for key in ('team1_id', 'team2_id'):
                    rows += get('/matches', {'page[offset]': 0, 'page[limit]': 100, 'sort': '-start_date',
                                             'filter[matches.status][eq]': 'finished', f'filter[matches.{key}][eq]': tid,
                                             'with': 'teams,games,tournament'}).get('results', [])
                    time.sleep(0.7)
                return {'team_id': tid, 'slug': slug_, 'matches': rows}
            hist = cached(os.path.join(out, 'history', f"{t['slug']}.json"), fetch)
            rec = {'pre': defaultdict(lambda: [0, 0]), 'cur': defaultdict(lambda: [0, 0])}
            seen = set()
            for x in hist['matches']:
                if x['id'] in seen or x['start_date'][:10] < since:
                    continue
                seen.add(x['id'])
                windows = ('pre', 'cur') if x['start_date'][:10] < start else ('cur',)
                for g in x.get('games') or []:
                    if g.get('status') != 'finished' or not g.get('map_name'):
                        continue
                    won = (g.get('winner_team_clan') or {}).get('team_id') == t['id']
                    lost = (g.get('loser_team_clan') or {}).get('team_id') == t['id']
                    if won or lost:
                        mp = g['map_name'].replace('de_', '').capitalize()
                        for w in windows:
                            rec[w][mp][0 if won else 1] += 1
            team_maps[t['name']] = {w: dict(v) for w, v in rec.items()}
    with open(os.path.join(out, 'team_maps.json'), 'w') as f:
        json.dump(team_maps, f, ensure_ascii=False, indent=1)

    for name, rec in sorted(team_maps.items(), key=lambda kv: -sum(a for a, b in kv[1]['pre'].values()) / max(1, sum(a + b for a, b in kv[1]['pre'].values()))):
        w = sum(a for a, b in rec['pre'].values())
        n = sum(a + b for a, b in rec['pre'].values())
        print(f"{name:22s} pre {w}-{n - w} ({100 * w / max(n, 1):.0f}%)  " + '  '.join(f'{k} {a}-{b}' for k, (a, b) in sorted(rec['pre'].items())))
    print('top players:', ', '.join(f"{p['player']} {p['rating']}" for p in table[:5]))


if __name__ == '__main__':
    main()
