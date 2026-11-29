"""One stage of a Major, ready for its summary: teams, matches by Swiss round, maps and upsets.

Usage:   python3 stage_data.py <major-dir> <stage-number>
Example: python3 stage_data.py cs2-majors/2026-singapore 1

Needs, in <major-dir>/data/:
  majors_im.json     python3 majors_im.py /2026/singapore <major-dir>/data/majors_im.json
  matches.json, players.json    python3 major_data.py <major-dir>
  stageN_notes.json  optional, {team: one-line review}, written by the analyst
Writes <major-dir>/data/stageN_data.json:
  teams    team, alias, Valve world rank (VRS, from majors.im), region, record, advanced, maps and rounds won/lost,
           maps played with W-L, best player of the stage (Rating), roster, note
  matches  round, pool (both teams' record before the match), start, BO, teams and their world ranks,
           winner, series score, maps with round scores, upset
  maps     every map: round, BO, map number, teams, winner, round score, overtime, upset
An upset is a win by the team ranked lower in the Valve world ranking. Only this stage's matches are used.
"""
import json
import os
import sys
from collections import Counter

REGION = {'EU': '欧洲', 'AM': '美洲', 'AP': '亚太'}
ORDER = {'3-0': 0, '3-1': 1, '3-2': 2, '2-3': 3, '1-3': 4, '0-3': 5}


def main():
    major_dir, n = sys.argv[1].rstrip('/'), int(sys.argv[2])
    data_dir = os.path.join(major_dir, 'data')
    load = lambda name: json.load(open(os.path.join(data_dir, name)))
    major = json.load(open(os.path.join(major_dir, 'major.json')))
    stage = major['stages'][n - 1]['name']
    event = load('majors_im.json')
    notes_path = os.path.join(data_dir, f'stage{n}_notes.json')
    notes = json.load(open(notes_path)) if os.path.exists(notes_path) else {}

    # world rank and region for every team code, from any stage list that carries the VRS rank
    rank, region = {}, {}
    for rows in event['teams'].values():
        for r in rows:
            name = major['teams'][r['code']]['name']
            region.setdefault(name, REGION.get(r['region'], r['region']))
            if 'vrs_rank' in r:
                rank[name] = r['vrs_rank']
    stage_teams = [major['teams'][r['code']]['name'] for r in event['teams'][str(n - 1)]]
    alias = {t['name']: t.get('alias') for t in major['teams'].values()}

    ms = sorted((m for m in load('matches.json') if m['stage'] == stage), key=lambda m: (m['start'], m['id']))
    rec = {t: [0, 0] for t in stage_teams}
    matches, maps = [], []
    for m in ms:
        a, b = m['team_a'], m['team_b']
        ra, rb = rec[a], rec[b]
        if ra != rb:
            print('warning: teams with different records met', a, ra, b, rb)
        rnd = ra[0] + ra[1] + 1
        upset = int(rank[m['winner']] > rank[m['loser']])
        matches.append({'id': m['id'], 'round': rnd, 'pool': f'{ra[0]}-{ra[1]}', 'start': m['start'], 'date': m['start'][:10],
                        'format': f"BO{m['bo']}", 'team_a': a, 'rank_a': rank[a], 'team_b': b, 'rank_b': rank[b],
                        'winner': m['winner'], 'loser': m['loser'], 'series': m['series'],
                        'maps': ' · '.join(f"{x['map']} {x['a']}-{x['b']}" for x in m['maps']), 'upset': upset})
        for i, x in enumerate(m['maps']):
            w, l = (a, b) if x['a'] > x['b'] else (b, a)
            maps.append({'match_id': m['id'], 'round': rnd, 'bo': m['bo'], 'map_no': i + 1, 'map': x['map'], 'team_a': a, 'team_b': b,
                         'map_winner': w, 'map_loser': l, 'w_rounds': max(x['a'], x['b']), 'l_rounds': min(x['a'], x['b']),
                         'ot': int(max(x['a'], x['b']) > 13), 'upset': int(rank[w] > rank[l])})
        rec[m['winner']][0] += 1
        rec[m['loser']][1] += 1

    players = load('players.json')
    teams = []
    for t in stage_teams:
        w, l = rec[t]
        mine = [x for x in maps if t in (x['team_a'], x['team_b'])]
        won = Counter(x['map'] for x in mine if x['map_winner'] == t)
        lost = Counter(x['map'] for x in mine if x['map_loser'] == t)
        played = sorted(set(won) | set(lost), key=lambda k: (-(won[k] + lost[k]), -won[k], k))
        rw = sum(x['w_rounds'] if x['map_winner'] == t else x['l_rounds'] for x in mine)
        rl = sum(x['l_rounds'] if x['map_winner'] == t else x['w_rounds'] for x in mine)
        roster = [p for p in players if p['team'] == t and stage in p['by_stage']]
        roster.sort(key=lambda p: -p['by_stage'][stage]['maps'])
        star = max(roster, key=lambda p: p['by_stage'][stage]['rating']) if roster else None
        record = f'{w}-{l}'
        teams.append({'team': t, 'alias': alias.get(t), 'vrs_rank': rank[t], 'region': region[t], 'record': record, 'wins': w, 'losses': l,
                      'advanced': int(w == 3), 'order': ORDER.get(record, 9), 'maps_won': sum(won.values()), 'maps_lost': sum(lost.values()),
                      'round_diff': rw - rl, 'map_list': ' · '.join(f'{k} {won[k]}-{lost[k]}' for k in played),
                      'star': star['player'] if star else None, 'star_rating': star['by_stage'][stage]['rating'] if star else None,
                      'roster': ', '.join(p['player'] for p in roster), 'note': notes.get(t, '')})
    teams.sort(key=lambda r: (r['order'], r['vrs_rank']))
    out = {'teams': teams, 'matches': matches, 'maps': maps,
           'meta': {'major': major['name'], 'stage': stage, 'dates': major['stages'][n - 1].get('dates'),
                    'sources': {'world_rank_and_logos': 'majors.im' + major['majors_im'], 'maps_and_players': 'bo3.gg'},
                    'upset': '世界排名（Valve VRS）靠后的战队获胜'}}
    path = os.path.join(data_dir, f'stage{n}_data.json')
    with open(path, 'w') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f'{stage}: {len(teams)} teams, {len(matches)} matches, {len(maps)} maps, '
          f'{sum(m["upset"] for m in matches)} upsets -> {path}')
    missing = [t['team'] for t in teams if not t['note']]
    if missing and len(missing) < len(teams):
        print('no note yet:', ', '.join(missing))


if __name__ == '__main__':
    main()
