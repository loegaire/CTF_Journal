import json, hashlib, random

def gauss_mod(mat, rhs, p):
    n = len(mat); ncols = len(mat[0])
    m = [[v % p for v in row] + [rhs[i] % p] for i, row in enumerate(mat)]
    r = 0; piv = []
    for c in range(ncols):
        pr = next((i for i in range(r, n) if m[i][c]), None)
        if pr is None: continue
        m[r], m[pr] = m[pr], m[r]
        iv = pow(m[r][c], p - 2, p)
        m[r] = [(v * iv) % p for v in m[r]]
        for i in range(n):
            if i != r and m[i][c]:
                f = m[i][c]
                m[i] = [(m[i][j] - f * m[r][j]) % p for j in range(ncols + 1)]
        piv.append(c); r += 1
    for i in range(r, n):
        if all(m[i][j] == 0 for j in range(ncols)) and m[i][ncols]:
            return None
    sol = [0] * ncols
    for i, c in enumerate(piv): sol[c] = m[i][ncols]
    return sol

def solve_note14(obj):
    ev = obj['evidence'][0]['json']
    p = ev['p']; obs = ev['observations']
    deg = 9
    # f(x) = x^9 + sum c_j x^j; y - x^9 = sum c_j x^j
    rows = []; rhs = []
    for x, y in obs:
        x %= p; y %= p
        rows.append([pow(x, j, p) for j in range(deg)])
        rhs.append((y - pow(x, deg, p)) % p)
    rng = random.Random(42)
    n = len(obs); best = None
    for _ in range(20000):
        sel = rng.sample(range(n), deg)
        sol = gauss_mod([rows[i] for i in sel], [rhs[i] for i in sel], p)
        if sol is None: continue
        inl = [i for i in range(n) if (sum(sol[j]*rows[i][j] for j in range(deg)) + pow(obs[i][0] % p, deg, p)) % p == obs[i][1] % p]
        if best is None or len(inl) > len(best[1]):
            best = (sol, inl)
        if len(inl) == n - 5:
            break
    assert best is not None
    sol, inl = best
    assert len(inl) == n - 5, ('inliers', len(inl), n)
    # full coeffs constant-first including leading 1
    coeffs = sol + [1]
    def peval(x):
        r = 0
        for c in reversed(coeffs):
            r = (r*x + c) % p
        return r
    roots = [x for x in range(p) if peval(x) == 0]
    assert len(roots) == deg, ('roots', roots)
    assert roots == sorted(roots)
    bad_obs = [i for i in range(n) if i not in inl]
    ans = ','.join(map(str, sorted(roots)))
    sha_ok = hashlib.sha256(ans.encode()).hexdigest() == ev['answer_sha256']
    return {'coeffs': coeffs, 'roots': roots, 'n_inliers': len(inl), 'bad_obs_idx': bad_obs,
            'answer': ans, 'sha_ok': sha_ok}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page14.json'))
    res = solve_note14(obj)
    print('coeffs', res['coeffs'])
    print('n_inliers', res['n_inliers'], 'bad', res['bad_obs_idx'])
    print('roots', res['roots'])
    print('answer', res['answer'])
    print('sha_ok', res['sha_ok'])
