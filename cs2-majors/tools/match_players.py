"""Per-match player lines for one Major stage: every player's Rating 1.0, K-D, ADR in each match, and the
match MVP (best Rating on the winning side). Used for the round-by-round write-ups.

Usage:   python3 match_players.py <major-dir> <stage-number>
Writes <major-dir>/data/stageN_match_players.json  {match id: {"mvp": {...}, "players": [...]}}
Reads the same bo3.gg endpoints as major_data.py; per-map stats come from its cache. Team names come from
~/.cache/cs2-majors/<folder>/team_ids.json ({Major team name: bo3.gg team id}).
"""
import json
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from major_data import get, rating1  # noqa: E402


def main():
    major_dir, n = sys.argv[1].rstrip('/'), int(sys.argv[2])
    major = json.load(open(os.path.join(major_dir, 'major.json')))
    st = major['stages'][n - 1]
    cache = os.path.join(os.path.expanduser('~'), '.cache', 'cs2-majors', major['folder'], 'games')
    os.makedirs(cache, exist_ok=True)
    t = (get('/tournaments', {'filter[tournaments.slug][eq]': st['bo3_slug']}).get('results') or [])[0]
    params = {'filter[matches.tournament_id][eq]': t['id'], 'with': 'teams,games', 'page[limit]': 100,
              'filter[matches.status][eq]': 'finished'}
    if st.get('bo3_stage_id'):
        params['filter[matches.stage_id][eq]'] = st['bo3_stage_id']
    ms = get('/matches', params).get('results', [])
    ids = json.load(open(os.path.join(os.path.dirname(cache), 'team_ids.json')))  # written alongside bo3_form.py's cache
    name_by_id = {v: k for k, v in ids.items()}
    out = {}
    for m in ms:
        P = defaultdict(lambda: defaultdict(float))
        team_of = {}
        for g in m.get('games') or []:
            if g.get('status') != 'finished':
                continue
            path = os.path.join(cache, f"{g['id']}.json")
            if os.path.exists(path):
                stats = json.load(open(path))
            else:
                stats = get(f"/games/{g['id']}/players_stats"); json.dump(stats, open(path, 'w')); time.sleep(0.25)
            rounds = g.get('rounds_count') or ((g.get('winner_clan_score') or 0) + (g.get('loser_clan_score') or 0))
            for r in stats:
                pl = r['steam_profile']['player']
                nm = pl['nickname']
                tid = (r.get('team_clan') or {}).get('team_id')
                team_of[nm] = name_by_id.get(tid, r.get('clan_name'))
                p = P[nm]
                mk = r.get('multikills') or {}
                p['rounds'] += rounds; p['kills'] += r['kills']; p['deaths'] += r['death']; p['damage'] += r.get('damage') or 0
                for k in ('2', '3', '4', '5'):
                    p['k' + k] += mk.get(k, 0) or 0
        rows = [{'player': nm, 'team': team_of[nm], 'rating': round(rating1(p), 2), 'k': int(p['kills']), 'd': int(p['deaths']),
                 'adr': round(p['damage'] / p['rounds'], 1)} for nm, p in P.items() if p['rounds']]
        rows.sort(key=lambda x: -x['rating'])
        win = name_by_id.get(m.get('winner_team_id'))
        mvp = next((x for x in rows if x['team'] == win), rows[0] if rows else None)
        out[str(m['id'])] = {'mvp': mvp, 'players': rows}
    path = os.path.join(major_dir, 'data', f'stage{n}_match_players.json')
    json.dump(out, open(path, 'w'), ensure_ascii=False, indent=1)
    print(len(out), 'matches ->', path)


if __name__ == '__main__':
    main()
