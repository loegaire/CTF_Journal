import json, itertools, hashlib, random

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

def solve_note12(obj):
    ev = obj['evidence'][0]['json']
    tables = ev['tables']
    rng = random.Random(1)
    residues = []  # per table, vector of 5 residues mod p
    moduli = []
    table_info = []
    for ti, tb in enumerate(tables):
        p = tb['p']; rows = tb['rows']
        rows = [[v % p for v in r] for r in rows]
        n = len(rows)
        best = None
        for _ in range(5000):
            sel = rng.sample(range(n), 5)
            sol = gauss_mod([rows[i][:5] for i in sel], [rows[i][5] for i in sel], p)
            if sol is None: continue
            inl = [i for i in range(n) if sum(sol[j]*rows[i][j] for j in range(5)) % p == rows[i][5]]
            if best is None or len(inl) > len(best[1]):
                best = (sol, inl)
            if len(inl) == n - 3:
                break
        assert best is not None
        sol, inl = best
        assert len(inl) == n - 3, (ti, p, len(inl))
        bad = [i for i in range(n) if i not in inl]
        residues.append(sol); moduli.append(p)
        table_info.append({'p': p, 'n_inliers': len(inl), 'bad_rows': bad})
    # CRT per unknown
    def crt(pairs):  # list (residue, modulus)
        M = 1; x = 0
        for r, p in pairs:
            t = (r - x) % p * pow(M % p, p - 2, p) % p
            x += M * t
            M *= p
        return x, M
    values = []
    M_all = 1
    for p in moduli: M_all *= p
    for j in range(5):
        x, M = crt([(residues[i][j], moduli[i]) for i in range(len(moduli))])
        assert M == M_all
        assert 0 <= x < M_all
        values.append(x)
    ans = ','.join(map(str, values))
    sha_ok = hashlib.sha256(ans.encode()).hexdigest() == ev['answer_sha256']
    return {'values': values, 'product_moduli': M_all, 'table_info': table_info,
            'answer': ans, 'sha_ok': sha_ok, 'expected_sha': ev['answer_sha256']}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page12.json'))
    res = solve_note12(obj)
    print('product', res['product_moduli'])
    print('values', res['values'])
    print('table_info', res['table_info'])
    print('answer', res['answer'])
    print('sha_ok', res['sha_ok'])
