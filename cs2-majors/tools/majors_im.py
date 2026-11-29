"""Read an event's data from majors.im (team list, Valve world ranks (VRS), regions, played scores).

majors.im is a single-page app; each event's data ships inside a JavaScript chunk.
This script finds the chunk for an event path and parses it.

Usage:  python3 majors_im.py /2026/singapore [out.json]

Output:
  teams:  {"0": [...], "1": [...], ...}   stage index (0 = Stage 1) -> team rows
          row = code, name, seed (majors.im's team order, used for Swiss pairing), region,
                and vrs_rank (or "note", e.g. "3-0" for a team coming from the previous stage)
  scores: {"0": {"teamA-teamB": [[13, 6], ...]}, ...}   map scores, teamA's rounds first
"""
import json
import re
import sys
import urllib.request

BASE = 'https://majors.im'
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
TEAM = r'[A-Za-z_$]\("([^"]+)","([^"]+)",(\d+),(\d+|"[^"]*"),"([A-Z]{2})"\)'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8')


def parse_chunk(chunk):
    team_re = re.compile(TEAM)
    teams = {}
    team_nc = r'[A-Za-z_$]\("[^"]+","[^"]+",\d+,(?:\d+|"[^"]*"),"[A-Z]{2}"\)'
    lists = re.findall(r'=\[((?:' + team_nc + r',?)+)\]', chunk)
    for i, body in enumerate(lists):
        rows = []
        for code, name, seed, val, region in team_re.findall(body):
            row = {'code': code, 'name': name, 'seed': int(seed), 'region': region}
            if val.isdigit():
                row['vrs_rank'] = int(val)
            else:
                row['note'] = val.strip('"')
            rows.append(row)
        teams[str(i)] = rows
    scores = {}
    start = chunk.find('={0:{')
    if start >= 0:
        depth, j = 0, start + 1
        while j < len(chunk):
            depth += chunk[j] == '{'
            depth -= chunk[j] == '}'
            j += 1
            if depth == 0:
                break
        for stage, body in re.findall(r'(\d+):\{([^{}]*)\}', chunk[start + 1:j]):
            scores[stage] = {key: [[int(a), int(b)] for a, b in re.findall(r'\[(\d+),(\d+)\]', maps)]
                             for key, maps in re.findall(r'"([^"]+)":\[((?:\[\d+,\d+\],?)+)\]', body)}
    return teams, scores


def main():
    path = sys.argv[1]
    html = get(BASE + path)
    main_js = re.search(r'src="(/static/js/main\.[0-9a-f]+\.js)"', html).group(1)
    js = get(BASE + main_js)
    route = re.search(r'"' + re.escape(path) + r'":\(\)=>Promise\.all\(\[([^\]]*)\]\)', js)
    if not route:
        raise SystemExit('event path not found in the majors.im bundle: ' + path)
    chunk_ids = re.findall(r'\.e\((\d+)\)', route.group(1))
    hash_map = re.search(r'"static/js/"\+e\+"\."\+\{([^}]*)\}', js)
    hashes = dict(re.findall(r'(\d+):"([0-9a-f]{8})"', hash_map.group(1)))
    for cid in chunk_ids:
        chunk = get(f'{BASE}/static/js/{cid}.{hashes[cid]}.chunk.js')
        if not re.search(TEAM, chunk):
            continue
        teams, scores = parse_chunk(chunk)
        out = {'event': path, 'teams': teams, 'scores': scores}
        text = json.dumps(out, ensure_ascii=False, indent=1)
        if len(sys.argv) > 2:
            with open(sys.argv[2], 'w') as f:
                f.write(text)
        for stage, rows in teams.items():
            print(f'stage {int(stage) + 1}: ' + ', '.join(f"{r['name']} ({r.get('vrs_rank', r.get('note'))})" for r in rows))
        for stage, sc in scores.items():
            print(f'stage {int(stage) + 1}: {len(sc)} results')
        return
    raise SystemExit('no chunk with team data found')


if __name__ == '__main__':
    main()
