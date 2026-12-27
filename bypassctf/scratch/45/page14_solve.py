#!/usr/bin/env python3
"""Page 14: chirp slopes, N=89, base bin 14; pilot alphabet order -> bijection; decode recording."""
import json, os, hashlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

def fit_slope(seg, N, basebin=14):
    n = np.arange(N)
    res = []
    for s in range(-16, 17):
        theta = 2*np.pi*((basebin)*n/N + s*n*n/(2.0*N*N))
        A = np.column_stack([np.sin(theta), np.cos(theta)])
        coef, *_ = np.linalg.lstsq(A, seg, rcond=None)
        pred = A @ coef
        err = float(np.sum((seg - pred)**2))
        res.append((err, s))
    res.sort()
    return res[0][1], res[0][0], res[1][0]

def main():
    p = json.load(open(os.path.join(HERE, 'page14.json')))
    ev = {e['name']: e for e in p['evidence']}
    O = ev['observations.json']['json']
    pil = np.array(O['pilot'], float); rec = np.array(O['recording'], float)
    alpha = O['alphabet']
    N = len(pil) // len(alpha)
    print('N', N, 'recording symbols', len(rec)/N, 'alphabet', alpha)
    assert len(rec) % N == 0
    slopes = []
    for i, sym in enumerate(alpha):
        seg = pil[i*N:(i+1)*N]
        s, e0, e1 = fit_slope(seg, N)
        slopes.append(s)
        print('pilot', i, sym, 'slope', s, 'err %.0f vs next %.0f' % (e0, e1))
    print('slopes:', slopes)
    print('distinct:', len(set(slopes)), 'range ok:', all(-16 <= s <= 16 for s in slopes))
    assert len(set(slopes)) == 32
    sym2slope = dict(zip(alpha, slopes))
    slope2sym = {s: sym for sym, s in sym2slope.items()}
    nrec = len(rec)//N
    msg = []
    margins = []
    for i in range(nrec):
        seg = rec[i*N:(i+1)*N]
        s, e0, e1 = fit_slope(seg, N)
        margins.append((e1 - e0, e1/e0 if e0 > 0 else 0))
        msg.append(slope2sym[s])
    msg = ''.join(msg)
    print('margins min ratio', min(m[1] for m in margins), 'min rel', min(m[0] for m in margins))
    h = hashlib.sha256(msg.encode()).hexdigest()
    print('msg:', msg)
    print('sha:', h, 'expected', O['answer_sha256'], 'match', h == O['answer_sha256'])
    if h == O['answer_sha256']:
        print('ANSWER:', msg)
        json.dump({'answer': msg, 'sym2slope': sym2slope},
                  open(os.path.join(HERE, 'page14_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
