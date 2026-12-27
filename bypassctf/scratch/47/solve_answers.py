import json, itertools, sys

d = json.load(open(sys.argv[1]))
cal = d['calibration']

# --- CAL 0: linear register over F257 ---
c = cal[0]; p = c['p']; nin = c['input_width']; nout = c['output_width']
probes = c['probes']
def solve_mod(rows, rhs, p):
    # Gaussian elimination; returns one solution (assumes consistent/full rank)
    A = [list(map(lambda v: v % p, r)) + [rhs[i] % p] for i, r in enumerate(rows)]
    n = len(rows); m = len(rows[0])
    piv = []
    r = 0
    for col in range(m):
        sel = None
        for i in range(r, n):
            if A[i][col] % p: sel = i; break
        if sel is None: continue
        A[r], A[sel] = A[sel], A[r]
        inv = pow(A[r][col], -1, p)
        A[r] = [(v*inv) % p for v in A[r]]
        for i in range(n):
            if i != r and A[i][col] % p:
                f = A[i][col]
                A[i] = [(A[i][j] - f*A[r][j]) % p for j in range(m+1)]
        piv.append(col); r += 1
        if r == n: break
    # check consistency
    for i in range(r, n):
        if A[i][m] % p: raise ValueError("inconsistent")
    x = [0]*m
    for i, col in enumerate(piv): x[col] = A[i][m]
    return x
M = []
for j in range(nout):
    rows = [pr[0] for pr in probes if pr[1][j] is not None]
    rhs  = [pr[1][j] for pr in probes if pr[1][j] is not None]
    row = solve_mod(rows, rhs, p)
    # verify
    for pr in probes:
        if pr[1][j] is not None:
            assert sum(a*b for a,b in zip(row, pr[0])) % p == pr[1][j] % p
    M.append(row)
print("CAL0 matrix:", M)

# --- CAL 1: damaged polynomial over F65537 ---
c = cal[1]; p = c['p']; deg = c['degree_bound']; rows = c['rows']
# brute force: pick 7 points, interpolate, count matches
from itertools import combinations
xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
assert len(set(xs)) == len(xs)
def poly_from_points(pts, p):
    # Lagrange -> coefficient list const first, degree < len(pts)
    n = len(pts)
    coef = [0]*n
    for i in range(n):
        xi, yi = pts[i]
        # basis poly prod_{j!=i} (x - xj)/(xi - xj)
        b = [1]
        denom = 1
        for j in range(n):
            if j == i: continue
            xj = pts[j][0]
            # multiply b by (x - xj)
            nb = [0]*(len(b)+1)
            for k, v in enumerate(b):
                nb[k] = (nb[k] - v*xj) % p
                nb[k+1] = (nb[k+1] + v) % p
            b = nb
            denom = denom * (xi - xj) % p
        f = yi * pow(denom, -1, p) % p
        for k, v in enumerate(b):
            coef[k] = (coef[k] + v*f) % p
    return coef
def peval(coef, x, p):
    r = 0
    for v in reversed(coef): r = (r*x + v) % p
    return r
best = None
for idxs in combinations(range(len(rows)), deg+1):
    pts = [(xs[i], ys[i]) for i in idxs]
    coef = poly_from_points(pts, p)
    bad = [i for i in range(len(rows)) if peval(coef, xs[i], p) != ys[i] % p]
    if len(bad) == c['corrupt']:
        # pad to degree 6 if needed
        coef = coef + [0]*(deg+1-len(coef))
        best = (coef, bad); break
    if best is None and len(bad) < c['corrupt']:
        print("weird", len(bad))
assert best, "no poly"
coef1, bad1 = best
print("CAL1 coefs:", coef1, "corrupt:", bad1)

# --- CAL 2: CRT ---
c = cal[2]; mods = c['moduli']; ress = c['residues']
M2 = 1
for m in mods: M2 *= m
x = 0
for m, r in zip(mods, ress):
    Mi = M2 // m
    x = (x + r * Mi * pow(Mi, -1, m)) % M2
x %= M2
for m, r in zip(mods, ress): assert x % m == r % m
print("CAL2 crt:", x)

# --- CAL 3: subset moments over F257 ---
c = cal[3]; p = c['p']; elems = c['elements']; moms = c['moments_1_to_6']
found = []
for idxs in itertools.combinations(range(len(elems)), 6):
    ok = True
    for k, m in enumerate(moms, start=1):
        s = sum(pow(elems[i], k, p) for i in idxs) % p
        if s != m % p: ok = False; break
    if ok: found.append(list(idxs))
print("CAL3 subsets:", found)

print("JSON_RESULT", json.dumps({"M": M, "poly": [coef1, bad1], "crt": x, "subset": found}))
