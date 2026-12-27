"""Sweep route parameterisations and report harness results."""

import json
import pathlib
import sys

import mk
from cand_eval import evaluate, summarize

SMALL = mk.SMALL_FIRST


def pts_of(a1, b1, As, Bs, Ae, Be, order, first='small'):
    init = [(4, 1), (1, 1), (1, b1), (a1, b1), (a1, 1), (5, 1), (5, 3)]
    if first == 'small':
        init = list(SMALL)
    S = [(1, 1), (1, 26), (As, 26), (As, Bs), (1, Bs), (1, 1)]
    E = [(Ae, 1), (26, 1), (26, Be), (Ae, Be), (Ae, 1)]
    R = [(As, 26), (26, 26), (26, Be), (As - 1, Be), (As - 1, 26)]
    L = [(3, 1), (1, 1), (1, b1), (a1, b1), (a1, 1), (3, 1)]
    groups = {'S': S, 'E': E, 'R': R, 'L': L}
    pts = list(init)
    for c in order:
        pts += groups[c]
    return pts


def run(cand, sets):
    pts = pts_of(cand['a'], cand['b'], cand['As'], cand['Bs'], cand['Ae'],
                 cand['Be'], cand['order'], cand.get('first', 'small'))
    binp = mk.build(pts, stem='sw_' + cand['tag'])
    out = {'tag': cand['tag'], 'params': cand, 'code': pathlib.Path(binp).stat().st_size}
    for name, path in sets.items():
        res = evaluate(binp, path, workers=8)
        out[name] = summarize(res)
    return out


def main():
    base = pathlib.Path('.')
    sets = {
        'duel': sorted((base / 'duel529').glob('*.json')),
        'strong': [pathlib.Path(x.strip()) for x in (base / 'strong.txt').read_text().split() if x.strip()],
        'all': [pathlib.Path(x.strip()) for x in (base / 'all84.txt').read_text().split() if x.strip()],
    }
    try:
        cands = json.loads(sys.argv[1])
    except (IndexError, json.JSONDecodeError) as exc:
        print(f'usage: sweep.py <json-candidate-list> ({exc})', file=sys.stderr)
        raise SystemExit(2) from exc
    results = []
    for c in cands:
        r = run(c, sets)
        results.append(r)
        print(json.dumps(r), flush=True)
    pathlib.Path('sweep_out.json').write_text(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
