import json, hashlib, random

def gf_mul(a, b):
    r = 0
    for _ in range(8):
        if b & 1: r ^= a
        hi = a & 0x80
        a = (a << 1) & 0xff
        if hi: a ^= 0x1b
        b >>= 1
    return r

def gf_inv(a):
    assert a != 0
    r = 1; base = a; e = 254
    while e:
        if e & 1: r = gf_mul(r, base)
        base = gf_mul(base, base); e >>= 1
    return r

def gf_solve_square(X, Y):
    """X: n x n GF256 matrix, Y: n x m. Return U n x m or None."""
    n = len(X); m = len(Y[0])
    a = [row[:] + Y[i][:] for i, row in enumerate(X)]
    r = 0
    for c in range(n):
        pr = next((i for i in range(r, n) if a[i][c]), None)
        if pr is None: return None
        a[r], a[pr] = a[pr], a[r]
        iv = gf_inv(a[r][c])
        a[r] = [gf_mul(v, iv) for v in a[r]]
        for i in range(n):
            if i != r and a[i][c]:
                f = a[i][c]
                a[i] = [a[i][j] ^ gf_mul(f, a[r][j]) for j in range(n + m)]
        r += 1
    return [[a[i][n + j] for j in range(m)] for i in range(n)]

def gf_matmul_vec(U, x):
    # x length 7, U 8x7 -> return length 7: sum_{j<7} x_j*U[j][r] ^ U[7][r]
    out = []
    for r in range(7):
        v = U[7][r]
        for j in range(7):
            v ^= gf_mul(x[j], U[j][r])
        out.append(v)
    return out

def invert_7x7(M):
    # M rows
    X = [row[:] + [1 if i == j else 0 for j in range(7)] for i, row in enumerate(M)]
    r = 0
    for c in range(7):
        pr = next((i for i in range(r, 7) if X[i][c]), None)
        if pr is None: return None
        X[r], X[pr] = X[pr], X[r]
        iv = gf_inv(X[r][c])
        X[r] = [gf_mul(v, iv) for v in X[r]]
        for i in range(7):
            if i != r and X[i][c]:
                f = X[i][c]
                X[i] = [X[i][j] ^ gf_mul(f, X[r][j]) for j in range(14)]
        r += 1
    return [row[7:] for row in X]

def solve_note15(obj):
    ev = obj['evidence'][0]['json']
    probes = ev['probes']; target = ev['target']
    n = len(probes)
    rng = random.Random(11)
    best = None
    for trial in range(20000):
        sel = rng.sample(range(n), 8)
        X = [[p % 256 for p in probes[i][0]] + [1] for i in sel]
        Y = [[p % 256 for p in probes[i][1]] for i in sel]
        U = gf_solve_square(X, Y)
        if U is None: continue
        # count exact probe matches
        exact = 0; cellmatch = 0
        for xs, ys in probes:
            pred = gf_matmul_vec(U, [v % 256 for v in xs])
            if pred == [v % 256 for v in ys]: exact += 1
            cellmatch += sum(1 for a, b in zip(pred, ys) if a == b % 256)
        if best is None or (exact, cellmatch) > (best[0], best[1]):
            best = (exact, cellmatch, U)
        if exact >= n - 11:
            break
    exact, cellmatch, U = best
    print('best exact', exact, 'cellmatch', cellmatch, 'of', n * 7, 'trial', trial)
    return exact, cellmatch, U, probes, target

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page15.json'))
    exact, cellmatch, U, probes, target = solve_note15(obj)
    # print details of per-probe matches
    for pi, (xs, ys) in enumerate(probes):
        pred = gf_matmul_vec(U, [v % 256 for v in xs])
        diff = [k for k in range(7) if pred[k] != ys[k] % 256]
        if diff:
            print('probe', pi, 'diff positions', diff, 'x', xs, 'y', ys)

def solve_note15_full(obj):
    ev = obj['evidence'][0]['json']
    exact, cellmatch, U, probes, target = solve_note15(obj)
    # Build M (7x7) and b
    M = [[U[j][r] for j in range(7)] for r in range(7)]
    b = [U[7][r] for r in range(7)]
    Minv = invert_7x7(M)
    assert Minv is not None, 'M not invertible'
    def solve_x(y):
        z = [y[r] ^ b[r] for r in range(7)]
        x = []
        for r in range(7):
            v = 0
            for j in range(7):
                v ^= gf_mul(Minv[r][j], z[j])
            x.append(v)
        return x
    out = []
    for yv in target:
        y = [v % 256 for v in yv]
        x = solve_x(y)
        # verify forward
        pred = [(sum(0 for _ in []) ^ U[7][r] ^ 0) for r in range(7)]
        pred = []
        for r in range(7):
            v = b[r]
            for j in range(7): v ^= gf_mul(x[j], M[r][j])
            pred.append(v)
        assert pred == y
        out.extend(x)
    raw = bytes(out)
    stripped = raw.rstrip(b'\x00')
    variants = {'raw': raw, 'strip': stripped}
    matched = [k for k, v in variants.items() if hashlib.sha256(v).hexdigest() == ev['answer_sha256']]
    return {'M': M, 'b': b, 'Minv': Minv, 'raw': raw, 'stripped': stripped,
            'message': stripped.decode('latin1', 'replace'), 'sha_match': matched,
            'expected': ev['answer_sha256'], 'exact_probes': exact, 'cellmatch': cellmatch}
