"""Stage 3 (or any 16-team Valve Swiss stage) forecast: team strength from bo3.gg map results and betting
markets, BO3 map veto, and a Monte Carlo of the Swiss stage with Valve's pairing rules.

Usage:   python3 swiss_model.py <major-dir> <stage-number> [--sims 200000] [--out file.json]
Example: python3 swiss_model.py cs2-majors/2026-singapore 3

Needs <major-dir>/data/majors_im.json (seeds), the bo3.gg team histories cached by bo3_form.py
(~/.cache/cs2-majors/<folder>/history/<team id>.json) and <major-dir>/data/stageN_odds.json (optional:
{"Team A|Team B": p_A} market series probabilities for round 1, vig removed).

Strength model (all on the logit scale of a single map):
  results  ridge-regularised Bradley-Terry on map wins over the last 120 days, recency half-life 45 days,
           lower-tier matches down-weighted; per-map offsets shrunk hard towards 0
  ranking  HLTV world ranking points (data/hltv_ranks.json): 0.33 * ln(points), so a team with 10x the
           points is ~0.76 map-logits stronger
  blend    0.65 results + 0.35 ranking (0.35/0.65 when a team has fewer than 15 weighted maps), then the
           round-1 odds of this stage pull each pair halfway towards the market.
           (bo3.gg also stores odds with finished matches, but many are in-play prices that already know the
           result, so they are not used.)
Series:   BO1 = one map from a simple veto; BO3 = A bans, B bans, A picks, B picks, A bans, B bans, decider.
Swiss:    round 1 is seed i vs i+8; later rounds group teams by record, sort by Buchholz (sum of opponents'
          current win-loss difference) then initial seed, and pair highest vs lowest avoiding rematches
          (this reproduces majors.im's projection).
"""
import glob
import json
import math
import os
import random
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta

import numpy as np

POOL = ['Ancient', 'Anubis', 'Cache', 'Dust2', 'Inferno', 'Mirage', 'Nuke']
TIER_W = {'s': 1.0, 'a': 0.9, 'b': 0.6, 'c': 0.45, 'd': 0.35}


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def logit(p):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


def bo3_from_map(p):
    return p * p * (3 - 2 * p)


def map_from_bo3(q):
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if bo3_from_map(mid) < q:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def load_histories(cache_dir):
    games, matches = {}, {}
    for path in glob.glob(os.path.join(cache_dir, 'history', '*.json')):
        for m in json.load(open(path)):
            if m.get('status') != 'finished':
                continue
            matches[m['id']] = m
            for g in m.get('games') or []:
                if g.get('status') != 'finished' or not g.get('map_name'):
                    continue
                w = (g.get('winner_team_clan') or {}).get('team_id')
                l = (g.get('loser_team_clan') or {}).get('team_id')
                if not w or not l:
                    continue
                key = g.get('id') or (m['id'], g.get('number'))
                games[key] = {'match': m['id'], 'date': m['start_date'][:10], 'tier': (m.get('tier') or 'c').lower(),
                              'map': g['map_name'].replace('de_', '').capitalize(), 'w': w, 'l': l}
    return list(games.values()), list(matches.values())


def weight(day, today, tier, half_life=45):
    age = (today - date.fromisoformat(day)).days
    return 0.5 ** (age / half_life) * TIER_W.get(tier, 0.4)


def fit_results(games, today, days=120, lam_a=0.6, lam_b=4.0, iters=600):
    since = (today - timedelta(days=days)).isoformat()
    rows = [g for g in games if g['date'] >= since]
    ids = sorted({g['w'] for g in rows} | {g['l'] for g in rows})
    ix = {t: i for i, t in enumerate(ids)}
    mi = {m: i for i, m in enumerate(POOL)}
    W = np.array([ix[g['w']] for g in rows])
    L = np.array([ix[g['l']] for g in rows])
    M = np.array([mi.get(g['map'], -1) for g in rows])
    wt = np.array([weight(g['date'], today, g['tier']) for g in rows])
    n, k = len(ids), len(POOL)
    a = np.zeros(n)
    b = np.zeros((n, k))
    has = M >= 0
    lr = 0.5
    for _ in range(iters):
        d = a[W] - a[L] + np.where(has, b[W, np.maximum(M, 0)] - b[L, np.maximum(M, 0)], 0.0)
        p = 1 / (1 + np.exp(-d))
        g = wt * (1 - p)  # gradient of log-likelihood wrt d
        ga = np.bincount(W, g, n) - np.bincount(L, g, n) - lam_a * a
        gb = np.zeros((n, k))
        np.add.at(gb, (W[has], M[has]), g[has])
        np.add.at(gb, (L[has], M[has]), -g[has])
        gb -= lam_b * b
        tot = np.bincount(W, wt, n) + np.bincount(L, wt, n) + lam_a
        a += lr * ga / np.maximum(tot, 1.0)
        b += lr * gb / 6.0
    counts = np.bincount(W, wt, n) + np.bincount(L, wt, n)
    return {t: {'a': float(a[ix[t]]), 'b': {m: float(b[ix[t], mi[m]]) for m in POOL}, 'n': float(counts[ix[t]])}
            for t in ids}


class Model:
    def __init__(self, teams, strength, maps, r1_odds):
        self.teams, self.s, self.maps = teams, strength, maps
        self.cache = {}

    def map_p(self, a, b, m):
        return sigmoid(self.s[a] - self.s[b] + self.maps[a].get(m, 0.0) - self.maps[b].get(m, 0.0))

    def veto(self, a, b):
        """a = higher seed (team A). Returns the three maps in order."""
        left = list(POOL)
        pref = lambda m: self.maps[a].get(m, 0.0) - self.maps[b].get(m, 0.0)  # >0 good for a
        left.remove(min(left, key=pref))   # A bans its worst
        left.remove(max(left, key=pref))   # B bans its worst (A's best)
        pa = max(left, key=pref); left.remove(pa)   # A picks
        pb = min(left, key=pref); left.remove(pb)   # B picks
        left.remove(min(left, key=pref))   # A bans
        left.remove(max(left, key=pref))   # B bans
        return [pa, pb, left[0]]

    def series(self, a, b, bo=3):
        key = (a, b, bo)
        if key not in self.cache:
            if bo == 1:
                left = list(POOL)
                pref = lambda m: self.maps[a].get(m, 0.0) - self.maps[b].get(m, 0.0)
                while len(left) > 1:  # alternate bans, A first
                    left.remove(min(left, key=pref) if len(left) % 2 == 1 else max(left, key=pref))
                p = self.map_p(a, b, left[0])
            else:
                m1, m2, m3 = self.veto(a, b)
                p1, p2, p3 = self.map_p(a, b, m1), self.map_p(a, b, m2), self.map_p(a, b, m3)
                p = p1 * p2 + p1 * (1 - p2) * p3 + (1 - p1) * p2 * p3
            self.cache[key] = p
            self.cache[(b, a, bo)] = 1 - p
        return self.cache[key]


def pair_pool(pool, played):
    """pool: teams sorted best-first. Highest vs lowest available, no rematch (backtracking)."""
    if not pool:
        return []
    first, rest = pool[0], pool[1:]
    for j in range(len(rest) - 1, -1, -1):
        opp = rest[j]
        if opp in played[first]:
            continue
        sub = pair_pool(rest[:j] + rest[j + 1:], played)
        if sub is not None:
            return [(first, opp)] + sub
    return None


def simulate(model, seeds, sims, rng, bo_rule):
    n = len(seeds)
    seed_of = {t: i for i, t in enumerate(seeds)}
    out = defaultdict(lambda: defaultdict(int))
    samples = []
    for _ in range(sims):
        w = {t: 0 for t in seeds}
        l = {t: 0 for t in seeds}
        played = {t: set() for t in seeds}
        opps = {t: [] for t in seeds}
        done = {}
        rnd = 1
        pairs = [(seeds[i], seeds[i + n // 2]) for i in range(n // 2)]
        while True:
            for a, b in pairs:
                bo = bo_rule(rnd, w[a], l[a])
                p = model.series(a, b, bo)
                win, lose = (a, b) if rng.random() < p else (b, a)
                w[win] += 1; l[lose] += 1
                played[a].add(b); played[b].add(a)
                opps[a].append(b); opps[b].append(a)
            for t in seeds:
                if t not in done and (w[t] == 3 or l[t] == 3):
                    done[t] = f'{w[t]}-{l[t]}'
            active = [t for t in seeds if t not in done]
            if not active:
                break
            rnd += 1
            buch = {t: sum(w[o] - l[o] for o in opps[t]) for t in active}
            groups = defaultdict(list)
            for t in active:
                groups[(w[t], l[t])].append(t)
            pairs = []
            for rec in sorted(groups, key=lambda r: (-r[0], r[1])):
                pool = sorted(groups[rec], key=lambda t: (-buch[t], seed_of[t]))
                got = pair_pool(pool, played) or [(pool[i], pool[-1 - i]) for i in range(len(pool) // 2)]
                pairs += got
        for t, r in done.items():
            out[t][r] += 1
        samples.append(done)
    return out, samples


def main():
    major_dir = sys.argv[1].rstrip('/')
    stage_no = int(sys.argv[2])
    sims = int(sys.argv[sys.argv.index('--sims') + 1]) if '--sims' in sys.argv else 100000
    out_path = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    major = json.load(open(os.path.join(major_dir, 'major.json')))
    data = os.path.join(major_dir, 'data')
    cache = os.path.join(os.path.expanduser('~'), '.cache', 'cs2-majors', major['folder'])
    today = date.today()

    # stage teams and seeds from majors.im (previous-stage qualifiers fill the lower seeds)
    ev = json.load(open(os.path.join(data, 'majors_im.json')))
    code_name = {c: t['name'] for c, t in major['teams'].items()}
    seeds_path = os.path.join(data, f'stage{stage_no}_seeds.json')
    seeds = json.load(open(seeds_path))['seeds']

    # bo3.gg team ids
    form = json.load(open(os.path.join(data, 'team_form.json')))
    ids = json.load(open(os.path.join(cache, 'team_ids.json')))
    games, matches = load_histories(cache)
    res = fit_results(games, today)
    hltv = json.load(open(os.path.join(data, 'hltv_ranks.json')))
    pts = hltv.get('points', {})

    # put both scales on the same footing: center on the stage's teams
    tid = {t: ids[t] for t in seeds}
    ra = {t: res.get(tid[t], {}).get('a', 0.0) for t in seeds}
    rh = {t: 0.33 * math.log(max(pts.get(t) or 20, 20)) for t in seeds}
    ca, ch = np.mean(list(ra.values())), np.mean(list(rh.values()))
    strength, detail = {}, {}
    for t in seeds:
        nres = res.get(tid[t], {}).get('n', 0.0)
        wr = float(os.environ.get('W_RES', 0.65)) if nres >= 15 else 0.35
        strength[t] = wr * (ra[t] - ca) + (1 - wr) * (rh[t] - ch)
        detail[t] = {'results': round(ra[t] - ca, 3), 'ranking': round(rh[t] - ch, 3), 'n_maps_w': round(nres, 1),
                     'hltv_points': pts.get(t)}
    maps = {t: {m: res.get(tid[t], {}).get('b', {}).get(m, 0.0) for m in POOL} for t in seeds}

    # round-1 market odds for this stage: move each pair halfway towards the market
    odds_path = os.path.join(data, f'stage{stage_no}_odds.json')
    r1 = json.load(open(odds_path))['odds'] if os.path.exists(odds_path) else {}
    model = Model(seeds, strength, maps, r1)
    for key, pa in r1.items():
        a, b = key.split('|')
        cur = model.series(a, b, 3)
        pull = float(os.environ.get('R1_PULL', 0.5))
        target = (1 - pull) * cur + pull * pa
        # solve shift d added to a and subtracted from b so that series(a,b) == target
        lo, hi = -3.0, 3.0
        for _ in range(50):
            mid = (lo + hi) / 2
            strength[a] += mid; strength[b] -= mid; model.cache = {}
            v = model.series(a, b, 3)
            strength[a] -= mid; strength[b] += mid
            if v < target:
                lo = mid
            else:
                hi = mid
        strength[a] += (lo + hi) / 2; strength[b] -= (lo + hi) / 2
        model.cache = {}
        detail[a]['r1_shift'] = round((lo + hi) / 2, 3); detail[b]['r1_shift'] = round(-(lo + hi) / 2, 3)

    bo_rule = (lambda rnd, w, l: 3) if stage_no == 3 else (lambda rnd, w, l: 3 if (w == 2 or l == 2) else 1)
    rng = random.Random(7)
    out, samples = simulate(model, seeds, sims, rng, bo_rule)
    table = []
    for t in seeds:
        c = out[t]
        tot = sum(c.values())
        p = {k: c.get(k, 0) / tot for k in ['3-0', '3-1', '3-2', '2-3', '1-3', '0-3']}
        table.append({'team': t, 'seed': seeds.index(t) + 1, 'strength': round(strength[t], 3), **{k: round(v, 4) for k, v in p.items()},
                      'adv': round(p['3-1'] + p['3-2'], 4), 'qualify': round(p['3-0'] + p['3-1'] + p['3-2'], 4), **detail[t]})
    table.sort(key=lambda r: -r['qualify'])
    print(f"{'team':<14}{'str':>7}{'3-0':>7}{'3-1':>7}{'3-2':>7}{'2-3':>7}{'1-3':>7}{'0-3':>7}{'adv':>7}{'qual':>7}  res   hltv  maps")
    for r in table:
        print(f"{r['team']:<14}{r['strength']:>7.2f}" + ''.join(f"{100 * r[k]:>7.1f}" for k in ['3-0', '3-1', '3-2', '2-3', '1-3', '0-3', 'adv', 'qualify'])
              + f"  {r['results']:+.2f} {r['ranking']:+.2f} {r['n_maps_w']:5.1f}")
    # head-to-head BO3 table and vetoes for round 1
    print('\nround 1:')
    for i in range(8):
        a, b = seeds[i], seeds[i + 8]
        print(f"  {a} vs {b}: {100 * model.series(a, b, 3):.1f}%  maps {model.veto(a, b)}")
    if out_path:
        enc = {'3-0': 0, '3-1': 1, '3-2': 2, '2-3': 3, '1-3': 4, '0-3': 5}
        arr = np.array([[enc[s[t]] for t in seeds] for s in samples], dtype=np.int8)
        np.save(out_path.replace('.json', '_samples.npy'), arr)
        h2h = {a: {b: round(model.series(a, b, 3), 4) for b in seeds if b != a} for a in seeds}
        vetoes = {f'{a}|{b}': model.veto(a, b) for a in seeds for b in seeds if a != b}
        json.dump({'date': today.isoformat(), 'sims': sims, 'seeds': seeds, 'table': table, 'h2h': h2h, 'veto': vetoes,
                   'maps': {t: {m: round(v, 3) for m, v in maps[t].items()} for t in seeds}},
                  open(out_path, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
