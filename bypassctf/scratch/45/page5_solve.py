#!/usr/bin/env python3
"""Page 5: integer intercept + 6 linear + one pairwise interaction, 14 corrupt rows."""
import json, os, random, itertools, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    p = json.load(open(os.path.join(HERE, 'page5.json')))
    ev = {e['name']: e for e in p['evidence']}
    S = ev['samples.json']['json']
    nfeat = S['features']; bound = S['bound']; ncorrupt = S['corrupt_rows']
    rows = S['rows']
    N = len(rows)
    X = np.array([r['features'] for r in rows], dtype=float)
    Y = np.array([r['output'] for r in rows], dtype=float)
    print('rows', N, 'features', nfeat, 'bound', bound, 'corrupt', ncorrupt)
    rng = random.Random(777)
    best_overall = None
    for p_, q_ in itertools.combinations(range(nfeat), 2):
        A = np.column_stack([np.ones(N), X, X[:, p_] * X[:, q_]])
        found = None
        for it in range(4000):
            idx = rng.sample(range(N), 8)
            As = A[idx]; ys = Y[idx]
            try:
                sol = np.linalg.solve(As, ys)
            except np.linalg.LinAlgError:
                continue
            r = np.round(sol)
            if np.max(np.abs(sol - r)) > 1e-6:
                continue
            coef = r.astype(int)
            if np.max(np.abs(coef)) > bound:
                continue
            if coef[7] == 0:
                continue
            inl = np.where(np.abs(A @ coef.astype(float) - Y) < 1e-6)[0]
            if len(inl) >= N - ncorrupt:
                found = (inl, coef)
                break
        if found:
            inl, coef = found
            print('PAIR', p_, q_, 'inliers', len(inl), 'coef', list(coef))
            if best_overall is None or len(inl) > len(best_overall[0]):
                best_overall = (inl, coef, p_, q_)
    assert best_overall is not None, 'no model found'
    inl, coef, p_, q_ = best_overall
    bad = [rows[i]['id'] for i in range(N) if i not in set(inl.tolist())]
    print('bad IDs:', bad, 'count', len(bad))
    assert len(bad) == ncorrupt
    # canonical answer
    pair_str = '%d,%d' % (p_, q_)
    coef_str = ','.join(str(int(v)) for v in coef)
    bad_str = ','.join(sorted(bad))
    ans = pair_str + '|' + coef_str + '|' + bad_str
    print('ANSWER:', ans)
    # verify
    for i in range(N):
        pred = int(round(A @ coef)) if False else None
    A = np.column_stack([np.ones(N), X, X[:, p_] * X[:, q_]])
    pred = A @ coef.astype(float)
    wrong = [i for i in range(N) if pred[i] != Y[i]]
    print('wrong rows:', [rows[i]['id'] for i in wrong], 'count', len(wrong))
    json.dump({'answer': ans, 'pair': [p_, q_], 'coef': [int(v) for v in coef], 'bad': bad},
              open(os.path.join(HERE, 'page5_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
