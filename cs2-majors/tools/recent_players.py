"""Recent player form for teams that have not played at this Major yet (or for any team): Rating 1.0, ADR,
KAST, HS% and opening duels from each team's recent maps on bo3.gg.

Usage:   python3 recent_players.py <major-dir> <since YYYY-MM-DD> <team> [<team> ...] [--tiers s,a] [--out file]
Example: python3 recent_players.py cs2-majors/2026-singapore 2026-10-15 MOUZ Vitality FURIA

Uses the team histories cached by bo3_form.py and team ids from ~/.cache/cs2-majors/<folder>/team_ids.json;
per-map player stats are cached under ~/.cache/cs2-majors/<folder>/games. Rating is HLTV's classic Rating 1.0
on bo3.gg numbers, the same as major_data.py (not HLTV's Rating 3.0). Players with the lowest headshot share on
a team are usually its AWPer, so the output marks the lowest HS% player of each team.
With --events SINCE it also lists each team's events since that day (all tiers) with every series result,
for the team background cards.
"""
import json
import os
import sys
import time
import urllib.request
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from major_data import get, rating1  # noqa: E402


def events(rows, tid, since, ids, cache):
    """[{event, tier, start, end, results: ["W Opp 2-0", ...]}] newest event first, results in play order."""
    tpath = os.path.join(cache, 'tournaments.json')
    tour = json.load(open(tpath)) if os.path.exists(tpath) else {}
    name_by_id = {v: k for k, v in ids.items()}
    seen, by_ev = set(), {}
    for m in sorted(rows, key=lambda m: m['start_date']):
        if m['id'] in seen or m.get('status') != 'finished' or m['start_date'][:10] < since:
            continue
        seen.add(m['id'])
        k = str(m['tournament_id'])
        if k not in tour:
            r = (get('/tournaments', {'filter[tournaments.id][eq]': m['tournament_id']}).get('results') or [{}])[0]
            tour[k] = {'name': r.get('name'), 'tier': r.get('tier')}
            time.sleep(0.2)
        opp = m['team2_id'] if m['team1_id'] == tid else m['team1_id']
        side = m.get('team2') if m['team1_id'] == tid else m.get('team1')
        oname = name_by_id.get(opp) or (side or {}).get('name') or '?'
        sc = (m['team1_score'], m['team2_score']) if m['team1_id'] == tid else (m['team2_score'], m['team1_score'])
        ev = by_ev.setdefault(k, {'event': tour[k]['name'], 'tier': tour[k]['tier'], 'start': m['start_date'][:10], 'results': []})
        ev['end'] = m['start_date'][:10]
        ev['results'].append(f"{'W' if m.get('winner_team_id') == tid else 'L'} {oname} {sc[0]}-{sc[1]}")
    json.dump(tour, open(tpath, 'w'))
    return sorted(by_ev.values(), key=lambda e: e['end'], reverse=True)


def main():
    major_dir, since = sys.argv[1].rstrip('/'), sys.argv[2]
    args = [a for a in sys.argv[3:] if not a.startswith('--')]
    tiers = sys.argv[sys.argv.index('--tiers') + 1].split(',') if '--tiers' in sys.argv else ['s', 'a']
    out_path = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    ev_since = sys.argv[sys.argv.index('--events') + 1] if '--events' in sys.argv else None
    skip = {out_path, ev_since, ','.join(tiers)}
    teams = [a for a in args if a not in skip]
    folder = json.load(open(os.path.join(major_dir, 'major.json')))['folder']
    cache = os.path.join(os.path.expanduser('~'), '.cache', 'cs2-majors', folder)
    ids = json.load(open(os.path.join(cache, 'team_ids.json')))
    os.makedirs(os.path.join(cache, 'games'), exist_ok=True)
    result = {}
    for t in teams:
        tid = ids[t]
        rows = json.load(open(os.path.join(cache, 'history', f'{tid}.json')))
        seen, games = set(), []
        for m in sorted(rows, key=lambda m: m['start_date'], reverse=True):
            if m['id'] in seen or m.get('status') != 'finished' or m['start_date'][:10] < since:
                continue
            if (m.get('tier') or '').lower() not in tiers:
                continue
            seen.add(m['id'])
            for g in m.get('games') or []:
                if g.get('status') == 'finished' and g.get('map_name'):
                    games.append(g)
        P = defaultdict(lambda: defaultdict(float))
        for g in games:
            path = os.path.join(cache, 'games', f"{g['id']}.json")
            if os.path.exists(path):
                stats = json.load(open(path))
            else:
                stats = get(f"/games/{g['id']}/players_stats")
                json.dump(stats, open(path, 'w'))
                time.sleep(0.25)
            rounds = g.get('rounds_count') or ((g.get('winner_clan_score') or 0) + (g.get('loser_clan_score') or 0))
            for r in stats:
                if (r.get('team_clan') or {}).get('team_id') != tid:
                    continue
                pl = (r.get('steam_profile') or {}).get('player') or {}
                name = pl.get('nickname') or r.get('nickname') or '?'
                p = P[name]
                mk = r.get('multikills') or {}
                p['maps'] += 1; p['rounds'] += rounds
                p['kills'] += r['kills']; p['deaths'] += r['death']; p['assists'] += r.get('assists') or 0
                p['hs'] += r.get('headshots') or 0; p['damage'] += r.get('damage') or 0
                p['fk'] += r.get('first_kills') or 0; p['fd'] += r.get('first_death') or 0
                p['kast_r'] += (r.get('kast') or 0) * rounds; p['clutches'] += r.get('clutches') or 0
                for k in ('2', '3', '4', '5'):
                    p['k' + k] += mk.get(k, 0) or 0
        out = []
        for name, p in P.items():
            if p['maps'] < max(2, len(games) * 0.3):
                continue
            out.append({'player': name, 'maps': int(p['maps']), 'rating': round(rating1(p), 2),
                        'adr': round(p['damage'] / p['rounds'], 1), 'kast': round(100 * p['kast_r'] / p['rounds'], 1),
                        'hs_pct': round(100 * p['hs'] / max(1, p['kills']), 1), 'kd': round(p['kills'] / max(1, p['deaths']), 2),
                        'opening_diff': int(p['fk'] - p['fd']), 'opening_per_round': round((p['fk'] + p['fd']) / p['rounds'], 3),
                        'clutches': int(p['clutches'])})
        out.sort(key=lambda x: -x['rating'])
        if out:
            min(out, key=lambda x: x['hs_pct'])['low_hs'] = True
        result[t] = {'since': since, 'tiers': tiers, 'maps': len(games), 'players': out}
        if ev_since:
            result[t]['events'] = events(rows, tid, ev_since, ids, cache)
        print(f"{t:<12} {len(games):>3} maps  " + '  '.join(
            f"{x['player']} {x['rating']:.2f}{'*' if x.get('low_hs') else ''}" for x in out))
    if out_path:
        json.dump(result, open(out_path, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
