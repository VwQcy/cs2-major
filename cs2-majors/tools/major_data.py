"""Build one Major's own data from bo3.gg: every finished match and map, and every player's totals.

Usage:   python3 major_data.py <major-dir> [--cache DIR]
Example: python3 major_data.py cs2-majors/2026-singapore

Reads <major-dir>/major.json (its stages with bo3.gg slugs, and its team names) and writes <major-dir>/data/:
  matches.json    every finished match of this Major: stage, start time, BO, teams, series, maps with round scores
  players.json    every player who has played a map at this Major, Rating high to low, with totals per stage
  team_maps.json  each team's map wins and losses at this Major and its match record in each stage
Only this Major's matches are read. Every Major has its own folder and major.json, so data never mixes.
Run it again after each match day; finished maps are cached under --cache
(default ~/.cache/cs2-majors/<folder>), the match lists are fetched fresh every time.

Rating = HLTV's classic Rating 1.0 formula on bo3.gg's per-map numbers. It is not HLTV's official
Rating 3.0; say so wherever it is shown.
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
MAPS = ['Ancient', 'Anubis', 'Cache', 'Dust2', 'Inferno', 'Mirage', 'Nuke', 'Overpass', 'Train', 'Vertigo']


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
    time.sleep(0.6)
    return data


def rating1(p):
    r, k, d = p['rounds'], p['kills'], p['deaths']
    one = k - 2 * p['k2'] - 3 * p['k3'] - 4 * p['k4'] - 5 * p['k5']
    multi = (one + 4 * p['k2'] + 9 * p['k3'] + 16 * p['k4'] + 25 * p['k5']) / r / 1.277
    return (k / r / 0.679 + 0.7 * (r - d) / r / 0.317 + multi) / 2.7


def totals(p):
    r, k, d, a = p['rounds'], p['kills'], p['deaths'], p['assists']
    return {'maps': int(p['maps']), 'rounds': int(r), 'kills': int(k), 'deaths': int(d), 'assists': int(a),
            'kda': round((k + a) / max(d, 1), 2), 'kd': round(k / max(d, 1), 2), 'kd_diff': int(k - d),
            'adr': round(p['damage'] / r, 1), 'kast': round(100 * p['kast_r'] / r, 1),
            'hs_pct': round(100 * p['hs'] / max(k, 1), 1), 'opening_diff': int(p['fk'] - p['fd']),
            'clutches': int(p['clutches']), 'rating': round(rating1(p), 2)}


def main():
    major_dir = sys.argv[1].rstrip('/')
    with open(os.path.join(major_dir, 'major.json')) as f:
        major = json.load(f)
    cache = sys.argv[sys.argv.index('--cache') + 1] if '--cache' in sys.argv else \
        os.path.join(os.path.expanduser('~'), '.cache', 'cs2-majors', major['folder'])
    os.makedirs(os.path.join(cache, 'games'), exist_ok=True)
    out_dir = os.path.join(major_dir, 'data')
    os.makedirs(out_dir, exist_ok=True)

    name_of, code_of = {}, {}
    for code, t in major['teams'].items():
        for n in t['bo3'] + [t['name']]:
            name_of[n] = t['name']
        code_of[t['name']] = code

    matches = []
    players = defaultdict(lambda: defaultdict(float))
    by_stage = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    info, unknown = {}, set()
    tours = {}
    for stage in major['stages']:
        slug = stage['bo3_slug']
        if slug not in tours:
            found = get('/tournaments', {'filter[tournaments.slug][eq]': slug}).get('results') or []
            tours[slug] = found[0]['id'] if found else None
        if not tours[slug]:
            print(f"{stage['name']}: bo3.gg has no tournament {slug} yet")
            continue
        rows = get('/matches', {'page[offset]': 0, 'page[limit]': 100, 'sort': 'start_date',
                                'filter[matches.tournament_id][eq]': tours[slug], 'with': 'teams,games'})['results']
        rows = [m for m in rows if m.get('status') == 'finished'
                and (not stage.get('bo3_stage_id') or m.get('stage_id') == stage['bo3_stage_id'])]
        print(f"{stage['name']}: {len(rows)} finished matches")
        for m in rows:
            team = {}
            for side in ('team1', 'team2'):
                raw = m[side]['name']
                if raw not in name_of:
                    unknown.add(raw)
                team[m[side]['id']] = name_of.get(raw, raw)
            a, b = team[m['team1']['id']], team[m['team2']['id']]
            games = sorted((g for g in m['games'] if g.get('status') == 'finished' and g.get('map_name')), key=lambda g: g['number'])
            map_rows = []
            for g in games:
                mp = g['map_name'].replace('de_', '').capitalize()
                wid = (g.get('winner_team_clan') or {}).get('team_id')
                winner = team.get(wid)
                ws, ls = g['winner_clan_score'], g['loser_clan_score']
                map_rows.append({'map': mp, 'a': ws if winner == a else ls, 'b': ls if winner == a else ws})
                stats = cached(os.path.join(cache, 'games', f"{g['id']}.json"), lambda gid=g['id']: get(f'/games/{gid}/players_stats'))
                for r in stats:
                    pl = r['steam_profile']['player']
                    slug_p = pl['slug']
                    info[slug_p] = {'player': pl['nickname'], 'team': team.get(r['team_clan']['team_id'], name_of.get(r['clan_name'], r['clan_name'])),
                                    'real_name': f"{pl.get('first_name') or ''} {pl.get('last_name') or ''}".strip(),
                                    'country': (pl.get('country') or {}).get('code'), 'image_url': pl.get('image_url')}
                    mk = r.get('multikills') or {}
                    for p in (players[slug_p], by_stage[slug_p][stage['name']]):
                        p['maps'] += 1
                        p['rounds'] += g['rounds_count']
                        p['kills'] += r['kills']
                        p['deaths'] += r['death']
                        p['assists'] += r['assists']
                        p['hs'] += r['headshots']
                        p['damage'] += r['damage']
                        p['kast_r'] += r['kast'] * g['rounds_count']
                        p['fk'] += r['first_kills']
                        p['fd'] += r['first_death']
                        p['clutches'] += r.get('clutches') or 0
                        for n in ('2', '3', '4', '5'):
                            p['k' + n] += int(mk.get(n) or 0)
            winner = team.get(m.get('winner_team_id')) or (a if m['team1_score'] > m['team2_score'] else b)
            series = f"{m['team1_score']}-{m['team2_score']}" if m['bo_type'] > 1 else (f"{map_rows[0]['a']}-{map_rows[0]['b']}" if map_rows else '')
            matches.append({'stage': stage['name'], 'id': m['id'], 'start': m['start_date'][:16], 'bo': m['bo_type'],
                            'team_a': a, 'team_b': b, 'winner': winner, 'loser': b if winner == a else a, 'series': series, 'maps': map_rows})

    stage_order = [s['name'] for s in major['stages']]
    table = []
    for slug_p, p in players.items():
        i = info[slug_p]
        row = {'slug': slug_p, 'player': i['player'], 'real_name': i['real_name'], 'country': i['country'],
               'team': i['team'], 'team_code': code_of.get(i['team']),
               'stages': ' + '.join(s for s in stage_order if s in by_stage[slug_p])}
        row.update(totals(p))
        row['by_stage'] = {s: totals(by_stage[slug_p][s]) for s in stage_order if s in by_stage[slug_p]}
        row['image_url'] = i['image_url']
        table.append(row)
    table.sort(key=lambda r: (-r['rating'], -r['adr'], r['player'].lower()))
    for n, r in enumerate(table):
        r['rank'] = n + 1

    teams = {}
    for m in matches:
        for t in (m['team_a'], m['team_b']):
            teams.setdefault(t, {'team': t, 'code': code_of.get(t), 'stages': {}, 'maps': defaultdict(lambda: [0, 0]), 'rounds': [0, 0]})
        for t in (m['team_a'], m['team_b']):
            rec = teams[t]['stages'].setdefault(m['stage'], [0, 0])
            rec[0 if m['winner'] == t else 1] += 1
        for mp in m['maps']:
            for t, mine, theirs in ((m['team_a'], mp['a'], mp['b']), (m['team_b'], mp['b'], mp['a'])):
                teams[t]['maps'][mp['map']][0 if mine > theirs else 1] += 1
                teams[t]['rounds'][0] += mine
                teams[t]['rounds'][1] += theirs
    team_maps = []
    for t in teams.values():
        w = sum(v[0] for v in t['maps'].values())
        l = sum(v[1] for v in t['maps'].values())
        team_maps.append({'team': t['team'], 'code': t['code'],
                          'stages': {s: f'{v[0]}-{v[1]}' for s, v in sorted(t['stages'].items(), key=lambda kv: stage_order.index(kv[0]))},
                          'maps': {k: v for k, v in sorted(t['maps'].items(), key=lambda kv: MAPS.index(kv[0]) if kv[0] in MAPS else 99)},
                          'all': [w, l], 'round_diff': t['rounds'][0] - t['rounds'][1]})
    team_maps.sort(key=lambda r: (-r['all'][0] / max(1, sum(r['all'])), -sum(r['all']), r['team']))

    for name, data in (('matches.json', matches), ('players.json', table), ('team_maps.json', team_maps)):
        with open(os.path.join(out_dir, name), 'w') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    if unknown:
        print('team names missing from major.json (add them):', ', '.join(sorted(unknown)))
    print(f'{len(matches)} matches, {sum(len(m["maps"]) for m in matches)} maps, {len(table)} players, {len(team_maps)} teams -> {out_dir}')
    print('top players:', ', '.join(f"{p['player']} {p['rating']}" for p in table[:5]))


if __name__ == '__main__':
    main()
