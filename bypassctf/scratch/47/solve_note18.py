import json, random, itertools
from fractions import Fraction

def solve_linear_exact(A, b):
    """A: list of rows (len n), b: list. Returns list of Fraction or None."""
    n = len(A); m = len(A[0])
    M = [[Fraction(v) for v in A[i]] + [Fraction(b[i])] for i in range(n)]
    r = 0; piv = []
    for c in range(m):
        pr = next((i for i in range(r, n) if M[i][c] != 0), None)
        if pr is None: continue
        M[r], M[pr] = M[pr], M[r]
        pv = M[r][c]
        M[r] = [v / pv for v in M[r]]
        for i in range(n):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][j] - f * M[r][j] for j in range(m + 1)]
        piv.append(c); r += 1
    for i in range(r, n):
        if all(M[i][j] == 0 for j in range(m)) and M[i][m] != 0:
            return None
    if len(piv) < m:
        return None  # underdetermined
    sol = [Fraction(0)] * m
    for i, c in enumerate(piv):
        sol[c] = M[i][m]
    return sol

def solve_note18(obj):
    ev = obj['evidence'][0]['json']
    nfeat = ev['features']; bound = ev['bound']; rows = ev['rows']
    n = len(rows); corrupt = ev['corrupt_rows']
    data = []
    for r in rows:
        x = r['features'][:nfeat]
        data.append((r['id'], x, r['output']))
    rng = random.Random(1234)
    best_overall = None
    for a, b in itertools.combinations(range(nfeat), 2):
        def design(x):
            return [1] + list(x) + [x[a] * x[b]]
        best = None
        for trial in range(2000):
            sel = rng.sample(range(n), 8)
            A = [design(data[i][1]) for i in sel]
            bb = [data[i][2] for i in sel]
            sol = solve_linear_exact(A, bb)
            if sol is None: continue
            if any(s.denominator != 1 for s in sol): continue
            coefs = [int(s) for s in sol]
            if any(abs(v) > bound for v in coefs): continue
            if coefs[-1] == 0: continue
            # count inliers
            inl = []
            for i in range(n):
                pred = sum(coefs[k] * design(data[i][1])[k] for k in range(8))
                if pred == data[i][2]: inl.append(i)
            if best is None or len(inl) > len(best[2]):
                best = (coefs, (a, b), inl)
            if len(inl) == n - corrupt:
                break
        if best is not None:
            print('pair', a, b, 'best inliers', len(best[2]), 'coefs', best[0])
            if best_overall is None or len(best[2]) > len(best_overall[2]):
                best_overall = best
    assert best_overall is not None, 'no model found'
    coefs, (a, b), inl = best_overall
    assert len(inl) == n - corrupt, (len(inl), n - corrupt)
    bad_ids = sorted(data[i][0] for i in range(n) if i not in inl)
    # Verify no other pair yields same inliers (uniqueness)
    ans = '%d,%d|%s|%s' % (a, b, ','.join(map(str, coefs)), ','.join(bad_ids))
    return {'pair': (a, b), 'coefs': coefs, 'n_inliers': len(inl), 'bad_ids': bad_ids, 'answer': ans}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page18.json'))
    res = solve_note18(obj)
    print('pair', res['pair'], 'inliers', res['n_inliers'])
    print('coefs', res['coefs'])
    print('bad', res['bad_ids'])
    print('answer', res['answer'])
