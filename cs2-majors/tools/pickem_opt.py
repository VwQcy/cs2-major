"""Choose Pick'Em picks for one Swiss stage from swiss_model.py's simulated outcomes.

Usage:   python3 pickem_opt.py <model.json> [--fix 3-0=Team ...] [--ban Team ...]
Reads <model.json> and <model>_samples.npy (one row per simulated stage, one column per seed:
0=3-0 1=3-1 2=3-2 3=2-3 4=1-3 5=0-3) and finds 2 x 3-0, 6 x advance (3-1/3-2), 2 x 0-3 picks that maximise
P(at least 5 correct), the stage's Pick'Em challenge, with the expected number correct as tie-break.
Prints the best set and the nearby alternatives, so the analyst can trade a little probability for judgement.
"""
import itertools
import json
import sys

import numpy as np


def score(S, p30, adv, p03):
    c = np.zeros(S.shape[0], dtype=np.int16)
    for i in p30:
        c += S[:, i] == 0
    for i in adv:
        c += (S[:, i] == 1) | (S[:, i] == 2)
    for i in p03:
        c += S[:, i] == 5
    return float((c >= 5).mean()), float(c.mean()), c


def main():
    path = sys.argv[1]
    m = json.load(open(path))
    S = np.load(path.replace('.json', '_samples.npy'))
    teams = m['seeds']
    ix = {t: i for i, t in enumerate(teams)}
    n = len(teams)
    P30 = (S == 0).mean(0)
    PADV = ((S == 1) | (S == 2)).mean(0)
    P03 = (S == 5).mean(0)

    best = None
    # 3-0 pairs and 0-3 pairs from the top candidates, advance = best 6 of the rest, then refine by swaps
    top30 = list(np.argsort(-P30)[:7])
    top03 = list(np.argsort(-P03)[:7])
    cands = []
    for a in itertools.combinations(top30, 2):
        for z in itertools.combinations(top03, 2):
            if set(a) & set(z):
                continue
            rest = [i for i in range(n) if i not in a and i not in z]
            adv = sorted(rest, key=lambda i: -PADV[i])[:6]
            pr, ev, _ = score(S, a, adv, z)
            cands.append((pr, ev, tuple(a), tuple(adv), tuple(z)))
    cands.sort(reverse=True)
    # local search on the best few
    seen = set()
    results = []
    for pr, ev, a, adv, z in cands[:12]:
        cur = (list(a), list(adv), list(z))
        cur_s = score(S, *cur)[:2]
        improved = True
        while improved:
            improved = False
            used = set(cur[0]) | set(cur[1]) | set(cur[2])
            free = [i for i in range(n) if i not in used]
            moves = []
            for slot in range(3):
                for k in range(len(cur[slot])):
                    for f in free:  # replace with an unused team
                        new = [list(x) for x in cur]
                        new[slot][k] = f
                        moves.append(new)
                    for slot2 in range(3):  # swap two picked teams between slots
                        if slot2 == slot:
                            continue
                        for k2 in range(len(cur[slot2])):
                            new = [list(x) for x in cur]
                            new[slot][k], new[slot2][k2] = cur[slot2][k2], cur[slot][k]
                            moves.append(new)
            for new in moves:
                s = score(S, *new)[:2]
                if s > cur_s:
                    cur, cur_s, improved = new, s, True
        key = (tuple(sorted(cur[0])), tuple(sorted(cur[1])), tuple(sorted(cur[2])))
        if key not in seen:
            seen.add(key)
            results.append((cur_s[0], cur_s[1], key))
    results.sort(reverse=True)
    name = lambda xs: ', '.join(teams[i] for i in xs)
    print('marginals (3-0 / advance 3-1+3-2 / 0-3):')
    for i in np.argsort(-PADV - P30):
        print(f'  {teams[i]:<13} 3-0 {100 * P30[i]:5.1f}   adv {100 * PADV[i]:5.1f}   0-3 {100 * P03[i]:5.1f}')
    print('\nbest sets  P(>=5)  E[correct]')
    for pr, ev, (a, adv, z) in results[:8]:
        print(f'  {100 * pr:5.1f}%  {ev:4.2f}   3-0: {name(a)} | adv: {name(adv)} | 0-3: {name(z)}')
    pr, ev, (a, adv, z) = results[0]
    _, _, c = score(S, a, adv, z)
    dist = np.bincount(c, minlength=11) / len(c)
    print('\ndistribution of correct picks for the best set:', ' '.join(f'{k}:{100 * v:.1f}%' for k, v in enumerate(dist) if v > 0.0005))


if __name__ == '__main__':
    main()
