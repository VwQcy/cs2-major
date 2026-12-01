"""Build the event library site's data files for one Major from its data folder.

Usage:   python3 site_data.py <major-dir> [site-dir]
Example: python3 site_data.py cs2-majors/2026-singapore

Writes <site-dir>/data/<file>.json (the Major's "site_file" in major.json, e.g. singapore_2026.json) and refreshes
the Major's 32 teams in <site-dir>/data/info.json. Then run build_site.py to copy icons and regenerate data.js.

Reads <major-dir>/data/:
  stageN_data.json (stage_data.py), stageN_pickem.json, stageN_match_players.json (match_players.py),
  players.json + players_sprite.json (major_data.py, player_photos.py), team_form.json (bo3_form.py),
  hltv_ranks.json, majors_im.json, stage_rounds.json, team_profiles.json,
  stage3_seeds.json, stage3_odds.json, stage3_model.json (swiss_model.py), stage3_picks.json, stage3_paths.json,
  stage3_recent.json (recent_players.py)
Each key of the output is one dataset in sources.json (sg_* for Singapore).
"""
import json
import os
import sys

MAPS = ['Ancient', 'Anubis', 'Cache', 'Dust2', 'Inferno', 'Mirage', 'Nuke']
STAGE_NAMES = {1: '第一阶段', 2: '第二阶段', 3: '第三阶段'}
REGION = {'EU': '欧洲', 'AM': '美洲', 'AP': '亚太'}
ADV = ('3-0', '3-1', '3-2')


def main():
    major_dir = sys.argv[1].rstrip('/')
    site = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(major_dir))), 'site')
    site = os.path.abspath(site)
    data = os.path.join(major_dir, 'data')
    load = lambda name: json.load(open(os.path.join(data, name), encoding='utf-8'))
    opt = lambda name: load(name) if os.path.exists(os.path.join(data, name)) else None
    major = json.load(open(os.path.join(major_dir, 'major.json'), encoding='utf-8'))
    code_of = {t['name']: c for c, t in major['teams'].items()}
    hltv = load('hltv_ranks.json')
    rank = hltv['ranks']
    ev = load('majors_im.json')
    vrs, region, entry = {}, {}, {}
    for st, rows in ev['teams'].items():
        for r in rows:
            name = major['teams'][r['code']]['name']
            region.setdefault(name, REGION.get(r['region'], r['region']))
            if 'vrs_rank' in r:
                vrs[name] = r['vrs_rank']
                entry.setdefault(name, int(st) + 1)
    stages = {n: opt(f'stage{n}_data.json') for n in (1, 2)}
    stages = {n: s for n, s in stages.items() if s}
    rec = {n: {t['team']: t['record'] for t in s['teams']} for n, s in stages.items()}
    out = {}

    # ---- per stage: pick'em, teams, matches, maps, map table, MVPs ----
    for n, s in stages.items():
        p = '' if n == 1 else f's{n}_'
        pick = opt(f'stage{n}_pickem.json')
        if pick:
            rows = []
            for i, x in enumerate(pick['picks'], 1):
                actual = rec[n].get(x['team'])
                ok = (x['slot'] == '3-0' and actual == '3-0') or (x['slot'] == '晋级' and actual in ('3-1', '3-2')) or \
                     (x['slot'] == '0-3' and actual == '0-3')
                rows.append({'id': i, 'slot': x['slot'], 'team': x['team'], 'actual': actual, 'hltv_rank': rank.get(x['team']),
                             'correct': int(ok), 'why': x['why']})
            out[p + 'pickem'] = rows
        teams = []
        for t in s['teams']:
            row = dict(t)
            row['code'] = code_of.get(t['team'])
            nxt = rec.get(n + 1, {}).get(t['team'])
            if nxt:
                row[f's{n + 1}_record'] = nxt
            teams.append(row)
        out[p + 'teams'] = teams
        mp = opt(f'stage{n}_match_players.json') or {}
        matches = []
        for m in s['matches']:
            row = {k: v for k, v in m.items() if k != 'start'}
            mvp = (mp.get(str(m['id'])) or {}).get('mvp')
            if mvp:
                row.update({'mvp': mvp['player'], 'mvp_rating': mvp['rating'], 'mvp_kd': f"{mvp['k']}-{mvp['d']}"})
            matches.append(row)
        out[p + 'matches'] = matches
        out[p + 'maps'] = s['maps']
        tab = []
        for t in s['teams']:
            row = {'team': t['team'], 'code': code_of.get(t['team']), 'hltv_rank': t.get('hltv_rank'), 'record': t['record'],
                   'order': t['order'], 'round_diff': t['round_diff']}
            for m in MAPS + ['all']:
                row[m + '_w'] = row[m + '_l'] = 0
            for x in s['maps']:
                if t['team'] not in (x['team_a'], x['team_b']):
                    continue
                k = '_w' if x['map_winner'] == t['team'] else '_l'
                row[x['map'] + k] += 1
                row['all' + k] += 1
            tab.append(row)
        out['stage1_maps' if n == 1 else f's{n}_stage_maps'] = tab

    # ---- players (whole Major) and their per-stage lines ----
    sprite = opt('players_sprite.json') or {'index': {}}
    players, lines = [], []
    for x in load('players.json'):
        face = sprite['index'].get(x['slug'], -1)
        players.append({'id': x['slug'], 'player': x['player'], 'real_name': x.get('real_name'), 'country': x.get('country'),
                        'team': x['team'], 'code': x['team_code'], 'stages': x['stages'], 'maps': x['maps'], 'rounds': x['rounds'],
                        'kda': x['kda'], 'kd': x['kd'], 'adr': x['adr'], 'kast': x['kast'], 'hs_pct': x['hs_pct'],
                        'opening_diff': x['opening_diff'], 'rating': x['rating'], 'face': face})
        for st, v in x['by_stage'].items():
            n = next((k for k, name in STAGE_NAMES.items() if name == st), None)
            lines.append({'stage': n, 'team': x['team'], 'id': x['slug'], 'player': x['player'], 'face': face, 'maps': v['maps'],
                          'rating': v['rating'], 'adr': v['adr'], 'kast': v['kast'], 'hs_pct': v['hs_pct'],
                          'opening_diff': v['opening_diff'], 'kd': v['kd']})
    out['players'] = players
    lines.sort(key=lambda r: (r['stage'], r['team'], -r['rating']))
    out['stage_players'] = lines

    # ---- three-month map form for all 32 teams ----
    form = load('team_form.json')
    tm = []
    for name in major['teams'].values():
        t = name['name']
        cur = form['teams'].get(t, {}).get('cur', {'maps': {}, 'all': [0, 0], 'matches': 0})
        s1, s2 = rec.get(1, {}).get(t), rec.get(2, {}).get(t)
        out_now = (s1 and s1 not in ADV) or (s2 and s2 not in ADV)
        row = {'team': t, 'code': code_of[t], 'hltv_rank': rank.get(t), 'vrs_rank': vrs.get(t), 'region': region.get(t),
               'entry': entry.get(t), 'group': 'out' if out_now else 'live', 'stage1': s1, 'stage2': s2}
        for m in MAPS:
            w, l = cur['maps'].get(m, [0, 0])
            row[m + '_w'], row[m + '_l'] = w, l
        row['all_w'], row['all_l'] = cur['all']
        row['all_pct'] = round(100 * cur['all'][0] / max(1, sum(cur['all'])))
        row['matches_n'] = cur['matches']
        tm.append(row)
    tm.sort(key=lambda r: (r['entry'] or 9, r['hltv_rank'] or 999))
    out['team_maps'] = tm

    # ---- round-by-round write-ups and team profiles ----
    rounds = opt('stage_rounds.json') or {}
    out['rounds'] = [{'stage': int(st), **r} for st, rs in rounds.items() if st.isdigit() for r in rs]
    prof = (opt('team_profiles.json') or {}).get('teams', {})
    out['profiles'] = [{'team': t, 'code': code_of.get(t), **v} for t, v in prof.items()]

    # ---- Stage 3: seeds, round 1, model, picks, paths, team cards ----
    seeds = opt('stage3_seeds.json')
    model = opt('stage3_model.json')
    if seeds and model:
        odds = (opt('stage3_odds.json') or {}).get('odds', {})
        paths = opt('stage3_paths.json') or {}
        txt = {(x['a'], x['b']): x for x in paths.get('r1', [])}
        S = seeds['seeds']
        r1 = []
        for i in range(8):
            a, b = S[i], S[i + 8]
            x = txt.get((a, b), {})
            r1.append({'id': i + 1, 'a': a, 'b': b, 'rank_a': rank.get(a), 'rank_b': rank.get(b), 'time': x.get('time'),
                       'p_model': model['h2h'][a][b], 'p_market': odds.get(f'{a}|{b}'), 'maps': ' · '.join(model['veto'][f'{a}|{b}']),
                       'text': x.get('text', '')})
        r1.sort(key=lambda r: (r['time'] or '', r['id']))
        out['s3_r1'] = r1
        out['s3_model'] = [{**{k: r[k] for k in ('team', 'seed', 'strength', '3-0', '3-1', '3-2', '2-3', '1-3', '0-3', 'adv', 'qualify')},
                            'hltv_rank': rank.get(r['team']), 'vrs_rank': vrs.get(r['team']), 'p30': r['3-0'], 'p03': r['0-3']}
                           for r in model['table']]
        for r in out['s3_model']:
            for k in ('3-0', '3-1', '3-2', '2-3', '1-3', '0-3'):
                r['p' + k.replace('-', '')] = r.pop(k)
        picks = opt('stage3_picks.json')
        if picks:
            out['s3_picks'] = [{'id': i, 'hltv_rank': rank.get(x['team']), **x} for i, x in enumerate(picks['picks'], 1)]
            out['s3_pick_meta'] = [{'made': picks['made'], 'model': picks['model'], 'p_at_least_5': picks['p_at_least_5'],
                                    'p5_pct': round(100 * picks['p_at_least_5'], 1),
                                    'expected_correct': picks['expected_correct'], 'alternatives': picks['alternatives']}]
        out['s3_paths'] = [{'id': i, **x} for i, x in enumerate(paths.get('r2', []), 1)] + \
                          [{'id': 9, 'title': '第三轮', 'text': paths.get('r3', ''), 'img': None},
                           {'id': 10, 'title': '第四、五轮', 'text': paths.get('r45', ''), 'img': None}]
        recent = opt('stage3_recent.json') or {}
        cards = []
        mt = {r['team']: r for r in model['table']}
        for t in S:
            cur = form['teams'].get(t, {}).get('cur', {'maps': {}, 'all': [0, 0]})
            elig = {k: v for k, v in cur['maps'].items() if sum(v) >= 4}
            sm = lambda wl: (wl[0] + 1) / (wl[0] + wl[1] + 2)
            best = max(elig.items(), key=lambda kv: (sm(kv[1]), sum(kv[1]))) if elig else None
            worst = min(elig.items(), key=lambda kv: (sm(kv[1]), -sum(kv[1]))) if elig else None
            rc = recent.get(t, {})
            evs = [f"{e['event']}：" + '，'.join(e['results']) for e in rc.get('events', [])[:4]]
            pl = rc.get('players', [])
            cards.append({'team': t, 'code': code_of.get(t), 'seed': S.index(t) + 1, 'hltv_rank': rank.get(t), 'vrs_rank': vrs.get(t),
                          'region': region.get(t), 'from': 'invite' if entry.get(t) == 3 else 's2', 's2_record': rec.get(2, {}).get(t),
                          'form_w': cur['all'][0], 'form_l': cur['all'][1], 'form_pct': round(100 * cur['all'][0] / max(1, sum(cur['all']))),
                          'best_map': f'{best[0]} {best[1][0]}-{best[1][1]}' if best else None,
                          'worst_map': f'{worst[0]} {worst[1][0]}-{worst[1][1]}' if worst else None,
                          'qualify': mt[t]['qualify'], 'p30': mt[t]['3-0'], 'p03': mt[t]['0-3'], 'adv': mt[t]['adv'],
                          'events': ' | '.join(evs),
                          'players': ' · '.join(f"{x['player']}{'（狙）' if x.get('low_hs') else ''} {x['rating']:.2f}" for x in pl[:6]),
                          'players_since': rc.get('since')})
        out['s3_teams'] = cards

    out['meta'] = {'major': major['name'], 'compiled': max(m['date'] for s in stages.values() for m in s['matches']),
                   'players_through': '第二阶段结束（12 月 1 日）' if 2 in stages else '第一阶段结束',
                   'hltv_date': hltv['date'], 'form_pre': form['pre'], 'form_cur': form['cur'], 'upset': 'HLTV 世界排名靠后的战队获胜'}
    path = os.path.join(site, 'data', major.get('site_file', 'singapore_2026.json'))
    json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('wrote', path, ', '.join(f'{k} {len(v)}' for k, v in out.items() if isinstance(v, list)))

    # ---- info.json: this Major's 32 teams with their stage records ----
    ipath = os.path.join(site, 'data', 'info.json')
    info = json.load(open(ipath, encoding='utf-8'))
    pts = hltv.get('points', {})
    info['major_teams'] = [{'team': r['team'], 'code': r['code'], 'hltv_rank': r['hltv_rank'], 'hltv_points': pts.get(r['team']),
                            'vrs_rank': r['vrs_rank'], 'region': r['region'], 'entry': r['entry'], 'stage1': r['stage1'],
                            'stage2': r['stage2']} for r in sorted(tm, key=lambda r: (r['entry'] or 9, r['hltv_rank'] or 999))]
    json.dump(info, open(ipath, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('updated', ipath)


if __name__ == '__main__':
    main()
