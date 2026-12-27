#!/usr/bin/env python3
"""BypassCTF 11 "Firefly Archive" (jet-switch-1) solver.

Reads instance.json (vellum + glass moment archives + sealed flag) and recovers
the 21 jet records, the seal key, and the flag.

Math summary
------------
encode(jets) is the coefficient vector of a degree-25 homogeneous form
    F(X,Y,Z) = sum_jets [ w0*L0^25 + 25*w1*L0^24*L1 + w2*(300*L0^23*L1^2 + 25*L0^24*L2) ]
where L0 = xX + yY + Z, L1 = X + sY, L2 = cY for jet (x,y,s,c).
Equivalently F is the moment form of 21 order-2 jet functionals.  The jet at
each point is the 2nd-order contact element of F's apolar ideal: a form g lies
in the annihilator iff g(p)=0, Dg(p)=0, D^2g(p)=0 along each jet curve.

1. Kernel of the 10th-order derivative map g -> g(d)F is 3-dimensional; its
   three degree-10 forms recover the 21 points as their common zeros, and the
   slope/curvature at each point from g_X,s and the second derivative.
2. vellum gives (p, s, c_a) in the original chart; glass gives the transformed
   b-jets in the changed chart psi = L o C o R (C = standard Cremona).
3. The changed points lie 6-at-a-time on 7 conics (images of the 7 lines of the
   vellum arrangement) through the 3 rational base points q_i = L e_i.  Find the
   7 conics, then q_i, then undo psi and recover c_b at every vellum point.
4. records = (x, y, c_b - c_a) -> key_for -> decrypt + MAC-verify the seal.
"""
import sys, os, json, hashlib, hmac, itertools, random, math, struct
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)                      # challenge artifacts: jet_spec.py, challenge.py
from jet_spec import K, P, DEGREE, LINES, POINTS, key_for
import challenge as ch

P2 = P * P
ZERO = (0, 0)
ONE = (1, 0)

# --------------------------------------------------------------------------
# arithmetic in K = F_p[i] on plain (a,b) pairs
# --------------------------------------------------------------------------
def kp(x):
    if hasattr(x, 'a'):
        return (x.a, x.b)
    return (x[0], x[1])

def kmul(x, y):
    return ((x[0]*y[0] - x[1]*y[1]) % P, (x[0]*y[1] + x[1]*y[0]) % P)

def kadd(x, y):
    return ((x[0]+y[0]) % P, (x[1]+y[1]) % P)

def ksub(x, y):
    return ((x[0]-y[0]) % P, (x[1]-y[1]) % P)

def kneg(x):
    return ((-x[0]) % P, (-x[1]) % P)

def kinv(x):
    d = pow((x[0]*x[0] + x[1]*x[1]) % P, -1, P)
    return (x[0]*d % P, (-x[1])*d % P)

def kdiv(x, y):
    return kmul(x, kinv(y))

def kconj(x):
    return (x[0], (-x[1]) % P)

def k_to_K(x):
    return K(x[0], x[1])

# --------------------------------------------------------------------------
# univariate polynomials over K (lists low->high); generic field-level tools
# --------------------------------------------------------------------------
def ptrim(a):
    while a and a[-1] == ZERO:
        a.pop()
    return a

def pdivmod(a, b):
    a = a[:]
    b = ptrim(b[:])
    if not b:
        raise ZeroDivisionError
    inv = kinv(b[-1])
    q = [ZERO]*max(0, len(a)-len(b)+1)
    while len(a) >= len(b) and a:
        d = len(a)-len(b)
        coef = kmul(a[-1], inv)
        q[d] = coef
        for i in range(len(b)):
            a[d+i] = ksub(a[d+i], kmul(coef, b[i]))
        ptrim(a)
    return ptrim(q), a

def pgcd(a, b):
    a = ptrim(a[:]); b = ptrim(b[:])
    while b:
        a, b = b, pdivmod(a, b)[1]
    if a:
        inv = kinv(a[-1])
        a = [kmul(x, inv) for x in a]
    return a

def psub(a, b):
    n = max(len(a), len(b))
    return ptrim([ksub(a[i] if i < len(a) else ZERO, b[i] if i < len(b) else ZERO)
                  for i in range(n)])

def pmul(a, b):
    if not a or not b:
        return []
    out = [ZERO]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        if x == ZERO:
            continue
        for j, y in enumerate(b):
            if y != ZERO:
                out[i+j] = kadd(out[i+j], kmul(x, y))
    return ptrim(out)

def pmulmod(a, b, mod):
    return pdivmod(pmul(a, b), mod)[1]

def ppowmod(a, e, mod):
    r = [ONE]
    b = pdivmod(a[:], mod)[1]
    while e:
        if e & 1:
            r = pmulmod(r, b, mod)
        b = pmulmod(b, b, mod)
        e >>= 1
    return r

def monic(p):
    p = ptrim(p[:])
    if not p:
        return p
    inv = kinv(p[-1])
    return [kmul(x, inv) for x in p]

def exact_div(a, b):
    q, r = pdivmod(a, b)
    assert not r
    return q

# --------------------------------------------------------------------------
# linear algebra over K
# --------------------------------------------------------------------------
def rref_nullspace(rows, ncols):
    """Basis of the right nullspace of `rows` (list of length-ncols rows)."""
    A = [row[:] for row in rows]
    nr = len(A); piv = []; r = 0
    for c in range(ncols):
        pivrow = None
        for i in range(r, nr):
            if A[i][c] != ZERO:
                pivrow = i
                break
        if pivrow is None:
            continue
        A[r], A[pivrow] = A[pivrow], A[r]
        inv = kinv(A[r][c])
        A[r] = [kmul(z, inv) for z in A[r]]
        for i in range(nr):
            if i != r and A[i][c] != ZERO:
                f = A[i][c]
                A[i] = [ksub(A[i][j], kmul(f, A[r][j])) for j in range(ncols)]
        piv.append(c); r += 1
        if r == nr:
            break
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for fc in free:
        v = [ZERO]*ncols
        v[fc] = ONE
        for i, pc in enumerate(piv):
            v[pc] = ksub(ZERO, A[i][fc])
        basis.append(v)
    return basis

def mat_mulvec(M, v):
    return [kadd(kadd(kmul(M[i][0], v[0]), kmul(M[i][1], v[1])), kmul(M[i][2], v[2]))
            for i in range(3)]

def mat_inv(M):
    n = len(M)
    A = [M[i][:] + [ONE if i == j else ZERO for j in range(n)] for i in range(n)]
    for c in range(n):
        pivrow = next(i for i in range(c, n) if A[i][c] != ZERO)
        A[c], A[pivrow] = A[pivrow], A[c]
        inv = kinv(A[c][c])
        A[c] = [kmul(z, inv) for z in A[c]]
        for i in range(n):
            if i != c and A[i][c] != ZERO:
                f = A[i][c]
                A[i] = [ksub(A[i][j], kmul(f, A[c][j])) for j in range(2*n)]
    return [row[n:] for row in A]

def mat_transpose(M):
    return [list(col) for col in zip(*M)]

# --------------------------------------------------------------------------
# step 1: recover the points and jets from one moment encoding
# --------------------------------------------------------------------------
def falling(n, k):
    r = 1
    for i in range(k):
        r = r * (n - i) % P
    return r

def monomials3(d):
    return [(a, b, d-a-b) for a in range(d+1) for b in range(d+1-a)]

def left_kernel_forms(F, d=10):
    """Degree-d forms g with g(d_X,d_Y,d_Z) F = 0 (basis over F_p)."""
    mons = monomials3(d)
    outmons = monomials3(25-d)
    rows = []
    for (al, be, ga) in mons:
        row = []
        for (aa, bb, cc) in outmons:
            src = (aa+al, bb+be, cc+ga)
            coef = F.get(src, 0)
            if coef:
                row.append(coef * falling(src[0], al) % P * falling(src[1], be) % P
                           * falling(src[2], ga) % P)
            else:
                row.append(0)
        rows.append(row)
    # left kernel = right kernel of the transpose
    outdim = len(outmons); indim = len(mons)
    Mt = [[rows[j][i] for j in range(indim)] for i in range(outdim)]
    ns = rref_nullspace([[ (x, 0) for x in row] for row in Mt], indim)
    basis = [[v[i][0] % P for i in range(indim)] for v in ns]
    return mons, basis

def form_dict(vec, mons):
    d = {}
    for c, (a, b, g) in zip(vec, mons):
        if c:
            d[(a, b)] = (d.get((a, b), 0) + c) % P
    return d

def det_mod(mat):
    n = len(mat)
    A = [row[:] for row in mat]
    det = 1
    for c in range(n):
        pivrow = None
        for i in range(c, n):
            if A[i][c] % P:
                pivrow = i
                break
        if pivrow is None:
            return 0
        if pivrow != c:
            A[c], A[pivrow] = A[pivrow], A[c]
            det = (-det) % P
        det = det * A[c][c] % P
        inv = pow(A[c][c], -1, P)
        for i in range(c+1, n):
            if A[i][c] % P:
                f = A[i][c] * inv % P
                for j in range(c, n):
                    A[i][j] = (A[i][j] - f * A[c][j]) % P
    return det

def resultant_in_X(d1, d2, degX1, degX2):
    """Return polynomial Res_Y(g1,g2)(X) as list of F_p coeffs low->high.

    d1,d2 are the Y-degrees; degX1,degX2 the X-degrees.  The resulting
    polynomial has degree <= d1*degX2 + d2*degX1, recovered by evaluation and
    finite-difference interpolation.
    """
    bound = d1*degX2 + d2*degX1
    assert bound < P
    vals = []
    n = d1 + d2
    for X0 in range(bound+1):
        # evaluate every monomial coefficient at X0; build Sylvester matrix
        # g_i(X0, Y) = sum_b c_b(X0) Y^b
        c1 = [0]*(d1+1)
        for (a, b), coef in G1.items():
            c1[b] = (c1[b] + coef * pow(X0, a, P)) % P
        c2 = [0]*(d2+1)
        for (a, b), coef in G2.items():
            c2[b] = (c2[b] + coef * pow(X0, a, P)) % P
        M = [[0]*n for _ in range(n)]
        # Sylvester matrix: d2 rows of g1 (descending), d1 rows of g2 (descending)
        for r in range(d2):
            for b in range(d1+1):
                M[r][r + (d1 - b)] = c1[b]
        for r in range(d1):
            for b in range(d2+1):
                M[d2 + r][r + (d2 - b)] = c2[b]
        vals.append(det_mod(M))
    # Newton forward differences at 0,1,...,bound
    diffs = [vals]
    while len(diffs[-1]) > 1:
        prev = diffs[-1]
        diffs.append([(prev[i+1] - prev[i]) % P for i in range(len(prev)-1)])
    newton = [diffs[k][0] for k in range(bound+1)]   # coeff of binom(X,k)
    # convert Newton form to standard coefficients
    poly = [0]*(bound+1)
    basis_poly = [1]               # binom(X,0)
    fact = 1
    for k in range(bound+1):
        if k > 0:
            fact = fact * k % P
            # binom(X,k) = binom(X,k-1) * (X-(k-1))/k
            shifted = [(0 - (k-1)) % P] + [1]
            basis_poly = [ (x * pow(k, -1, P)) % P for x in poly_mul_int(basis_poly, shifted) ]
        for i, b in enumerate(basis_poly):
            poly[i] = (poly[i] + newton[k] * b) % P
    while poly and poly[-1] == 0:
        poly.pop()
    return poly

def poly_mul_int(a, b):
    out = [0]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] = (out[i+j] + x*y) % P
    return out

def split_linear_fp(poly, count_expect=None):
    """Split a squarefree F_p polynomial (given as F_p int coeffs) that is a
    product of linear factors over F_p into its roots."""
    roots = []
    h = [ (c, 0) for c in poly ]
    h = monic(h)

    def split(h):
        d = len(h)-1
        if d <= 0:
            return
        if d == 1:
            roots.append(kdiv(kneg(h[0]), h[1]))
            return
        for _ in range(300):
            a = ptrim([(random.randrange(P), 0) for _ in range(d)])
            if not a:
                continue
            b = ppowmod(a, (P-1)//2, h)
            g = pgcd(psub(b, [ONE]), h)
            if 0 < len(g)-1 < d:
                split(g)
                split(exact_div(h, g))
                return
        raise RuntimeError("Cantor-Zassenhaus split failed")
    split(h)
    return roots

def split_quadratics_fp(h):
    """Split squarefree F_p polynomial h (product of irreducible quadratics)
    into its irreducible quadratic factors (each as F_p int coeff list)."""
    out = []
    h = monic([(c, 0) for c in h])

    def split(h):
        d = len(h)-1
        if d == 0:
            return
        if d == 2:
            out.append([z[0] for z in h])
            return
        for _ in range(300):
            a = ptrim([(random.randrange(P), 0) for _ in range(d)])
            if not a:
                continue
            b = ppowmod(a, (P2-1)//2, h)
            g = pgcd(psub(b, [ONE]), h)
            if 0 < len(g)-1 < d:
                split(g)
                split(exact_div(h, g))
                return
        raise RuntimeError("quadratic EDF split failed")
    split(h)
    return out

def quad_roots_in_K(q):
    """Roots in K of monic irreducible quadratic q = X^2 + q1 X + q0 over F_p."""
    q0, q1 = q[0], q[1]
    disc = (q1*q1 - 4*q0) % P
    assert disc != 0 and pow(disc, (P-1)//2, P) == P-1
    b = pow((-disc) % P, (P+1)//4, P)          # sqrt(-disc) in F_p
    assert b*b % P == (-disc) % P
    sdisc = (0, b)
    inv2 = pow(2, -1, P)
    return [kmul(kadd(((-q1) % P, 0), sdisc), (inv2, 0)),
            kmul(ksub(((-q1) % P, 0), sdisc), (inv2, 0))]

def roots_in_K(poly_K):
    """All roots in K = F_{p^2} of a polynomial over K (assumed separable)."""
    h = monic(poly_K)
    if len(h) <= 1:
        return []
    # keep only factors of degree 1 over F_{p^2}: gcd(h, X^{p^2} - X)
    xpoly = [ZERO, ONE]
    xq = ppowmod(xpoly, P2, h)
    hk = pgcd(psub(xq, xpoly), h)
    if len(hk) <= 1:
        return []
    roots = []

    def split(g):
        d = len(g)-1
        if d <= 0:
            return
        if d == 1:
            roots.append(kdiv(kneg(g[0]), g[1]))
            return
        for _ in range(500):
            a = ptrim([(random.randrange(P), random.randrange(P)) for _ in range(d)])
            if not a:
                continue
            b = ppowmod(a, (P2-1)//2, g)
            gg = pgcd(psub(b, [ONE]), g)
            if 0 < len(gg)-1 < d:
                split(gg)
                split(exact_div(g, gg))
                return
        raise RuntimeError("root split over K failed")
    split(hk)
    return roots

def eval_form(d, x, y):
    s = ZERO
    for (a, b), c in d.items():
        s = kadd(s, kmul((c, 0), kmul(kpow(x, a), kpow(y, b))))
    return s

def kpow(x, e):
    r = ONE
    b = x
    while e:
        if e & 1:
            r = kmul(r, b)
        b = kmul(b, b)
        e >>= 1
    return r

def derivs(d):
    dx = {}; dy = {}; dxx = {}; dxy = {}; dyy = {}
    for (a, b), c in d.items():
        if a:
            dx[(a-1, b)] = (dx.get((a-1, b), 0) + c*a) % P
        if b:
            dy[(a, b-1)] = (dy.get((a, b-1), 0) + c*b) % P
        if a >= 2:
            dxx[(a-2, b)] = (dxx.get((a-2, b), 0) + c*a*(a-1)) % P
        if a and b:
            dxy[(a-1, b-1)] = (dxy.get((a-1, b-1), 0) + c*a*b) % P
        if b >= 2:
            dyy[(a, b-2)] = (dyy.get((a, b-2), 0) + c*b*(b-1)) % P
    return dx, dy, dxx, dxy, dyy

def recover_jets_from_encoding(entries):
    """entries: list of [a,b,coef] moments.  Returns dict point->(slope,curve)."""
    global G1, G2
    F = {(a, b, 25-a-b): c % P for a, b, c in entries}
    mons, basis = left_kernel_forms(F, 10)
    assert len(basis) == 3, ("expected 3 annihilator forms, got", len(basis))
    forms = [form_dict(v, mons) for v in basis]

    def ydeg(d):
        return max([b for (a, b) in d] or [0])
    def xdeg(d):
        return max([a for (a, b) in d] or [0])
    G1, G2 = forms[0], forms[1]                 # used by resultant_in_X
    res = resultant_in_X(ydeg(G1), ydeg(G2), xdeg(G1), xdeg(G2))
    assert res, "zero resultant"
    resK = [(c, 0) for c in res]
    resK = monic(resK)

    xpoly = [ZERO, ONE]
    # h = gcd(Res, X^{p^2} - X): roots lying in K
    xq = ppowmod(xpoly, P2, resK)
    h = pgcd(psub(xq, xpoly), resK)
    hlin = pgcd(psub(ppowmod(xpoly, P, resK), xpoly), h)
    cand_x = []
    if len(hlin) > 1:
        for r in split_linear_fp([z[0] for z in hlin]):
            cand_x.append(r)
    hquad = [z[0] for z in exact_div(h, hlin)] if len(hlin) > 1 else [z[0] for z in h]
    if len(hquad) > 1:
        for q in split_quadratics_fp(hquad):
            cand_x.extend(quad_roots_in_K(q))

    pts = {}
    for x in cand_x:
        ys = []
        for d in forms:
            maxb = ydeg(d)
            poly = [ZERO]*(maxb+1)
            for (a, b), c in d.items():
                poly[b] = kadd(poly[b], kmul((c, 0), kpow(x, a)))
            ys.append(ptrim(poly))
        g = pgcd(pgcd(ys[0], ys[1]), ys[2])
        if len(g) <= 1:
            continue
        for y in roots_in_K(g):
            if all(eval_form(d, x, y) == ZERO for d in forms):
                pts[(x, y)] = (y,)

    # slopes and curvatures from the annihilator forms
    ds_all = [derivs(d) for d in forms]
    jets = {}
    for (x, y) in pts:
        for (dx, dy, dxx, dxy, dyy) in ds_all:
            gy = eval_form(dy, x, y)
            if gy == ZERO:
                continue
            gx = eval_form(dx, x, y)
            s = kdiv(kneg(gx), gy)
            gxx = eval_form(dxx, x, y)
            gxy = eval_form(dxy, x, y)
            gyy = eval_form(dyy, x, y)
            num = kadd(kadd(gxx, kmul(kmul((2, 0), s), gxy)), kmul(kmul(s, s), gyy))
            c = kdiv(kneg(num), kmul((2, 0), gy))
            jets[(x, y)] = (s, c)
            break
        else:
            raise RuntimeError("no form with nonzero dg/dy at point")
    return jets, forms

# --------------------------------------------------------------------------
# step 2: projectivity + chart recovery (conics)
# --------------------------------------------------------------------------
def conic_row(p):
    x, y = kp(p[0]), kp(p[1])
    return [kmul(x, x), kmul(x, y), kmul(y, y), x, y, ONE]

def eval_conic(co, p):
    r = conic_row(p)
    s = ZERO
    for c, rr in zip(co, r):
        s = kadd(s, kmul(c, rr))
    return s

def norm_vec(v):
    for z in v:
        if z != ZERO:
            inv = kinv(z)
            return tuple(kmul(w, inv) for w in v)
    return None

def find_conics(S, want=7):
    rows_all = [conic_row(p) for p in S]
    found = {}
    for comb in itertools.combinations(range(len(S)), 5):
        ns = rref_nullspace([rows_all[i] for i in comb], 6)
        if len(ns) != 1:
            continue
        co = ns[0]
        on = [i for i in range(len(S)) if eval_conic(co, S[i]) == ZERO]
        if len(on) >= 6:
            key = norm_vec(co)
            if key not in found:
                found[key] = tuple(on)
                if len(found) == want:
                    break
    return [(norm_vec(list(k)), set(v)) for k, v in found.items()]

def line_through_pts(p, q):
    a = ksub(p[1], q[1]); b = ksub(q[0], p[0]); c = ksub(kmul(p[0], q[1]), kmul(q[0], p[1]))
    v = (a, b, c)
    for z in v:
        if z != ZERO:
            inv = kinv(z)
            return tuple(kmul(w, inv) for w in v)
    raise ValueError

def lines_of_pointset(S):
    cnt = {}
    for i, j in itertools.combinations(range(len(S)), 2):
        p = (kp(S[i][0]), kp(S[i][1])); q = (kp(S[j][0]), kp(S[j][1]))
        l = line_through_pts(p, q)
        cnt.setdefault(l, set()).update((i, j))
    return {l: pts for l, pts in cnt.items() if len(pts) >= 6}

def cross3(u, v):
    return (ksub(kmul(u[1], v[2]), kmul(u[2], v[1])),
            ksub(kmul(u[2], v[0]), kmul(u[0], v[2])),
            ksub(kmul(u[0], v[1]), kmul(u[1], v[0])))

def fit_projectivity(src_lines, dst_lines):
    """Find D (3x3 over K) with D a_i ~ b_i for a_i in src_lines, b_i in dst.
    Returns D (or None).  D = R^{-T} where R is the point projectivity."""
    for perm in itertools.permutations(range(len(dst_lines)), 4):
        rows = []
        for si, di in zip(range(4), perm):
            a = src_lines[si]; b = dst_lines[di]
            e0 = [ZERO]*9
            for j in range(3):
                e0[6+j] = kmul(b[1], a[j])
                e0[3+j] = ksub(e0[3+j], kmul(b[2], a[j]))
            e1 = [ZERO]*9
            for j in range(3):
                e1[j] = kmul(b[2], a[j])
                e1[6+j] = ksub(e1[6+j], kmul(b[0], a[j]))
            e2 = [ZERO]*9
            for j in range(3):
                e2[3+j] = kmul(b[0], a[j])
                e2[j] = ksub(e2[j], kmul(b[1], a[j]))
            rows.extend([e0, e1, e2])
        ns = rref_nullspace(rows, 9)
        if len(ns) != 1:
            continue
        D = [ns[0][0:3], ns[0][3:6], ns[0][6:9]]
        ok = True
        for si, di in zip(range(4), perm):
            w = mat_mulvec(D, src_lines[si])
            if any(z != ZERO for z in cross3(dst_lines[di], w)):
                ok = False
                break
        if not ok:
            continue
        used = set(perm)
        for si in range(4, len(src_lines)):
            w = mat_mulvec(D, src_lines[si])
            for di in range(len(dst_lines)):
                if di in used:
                    continue
                if all(z == ZERO for z in cross3(dst_lines[di], w)):
                    used.add(di)
                    break
            else:
                ok = False
                break
        if ok and len(used) == len(dst_lines):
            return D
    return None

def pt_h(p):
    return (kp(p[0]), kp(p[1]), ONE)

def h_to_aff(v):
    iz = kinv(v[2])
    return (kmul(v[0], iz), kmul(v[1], iz))

def apply_cremona_vec(v):
    return (kmul(v[1], v[2]), kmul(v[0], v[2]), kmul(v[0], v[1]))

def find_base_points(cons, S):
    """cons: list of (conic_coeffs, point_set); S: glass points.
    Returns the 3 rational base points q_i (as (x,y) pairs in K)."""
    conj_map = {tuple(co): i for i, (co, ps) in enumerate(cons)}
    pairs = []
    for i, (co, ps) in enumerate(cons):
        j = conj_map[tuple(kconj(z) for z in co)]
        if i < j:
            pairs.append((i, j))
    assert pairs, "no conjugate conic pair"
    i, j = pairs[0]
    co1, ps1 = cons[i]; co2, ps2 = cons[j]
    common = ps1 & ps2
    assert len(common) == 1
    hi = next(iter(common))
    hx, hy = kp(S[hi][0]), kp(S[hi][1])
    assert hx[1] == 0 and hy[1] == 0, "base point h not rational"

    def local_forms(co):
        c0, c1, c2, c3, c4, c5 = co
        a = kadd(kadd(kmul((2, 0), kmul(c0, hx)), kmul(c1, hy)), c3)
        b = kadd(kadd(kmul(c1, hx), kmul((2, 0), kmul(c2, hy))), c4)
        return (a, b), (c0, c1, c2)
    (a1, b1), Q1 = local_forms(co1)
    (a2, b2), Q2 = local_forms(co2)
    # directions of the other 3 intersections: L1*Q2 - L2*Q1 = 0
    f = psub(pmul([b1, a1], [Q2[2], Q2[1], Q2[0]]),
             pmul([b2, a2], [Q1[2], Q1[1], Q1[0]]))
    f = ptrim(f)
    assert all(z[0] % P == 0 for z in f) or all(z[1] % P == 0 for z in f)
    roots = list(set(roots_in_K(f)))
    dirs = [(r, ONE) for r in roots]
    if len(f)-1 < 3:
        dirs += [(ONE, ZERO)] * (3-(len(f)-1))
    qs = []
    for (u, v) in dirs:
        L1v = kadd(kmul(a1, u), kmul(b1, v))
        Qv = kadd(kadd(kmul(Q1[0], kmul(u, u)), kmul(Q1[1], kmul(u, v))),
                  kmul(Q1[2], kmul(v, v)))
        if Qv == ZERO:
            continue
        t = kdiv(kneg(L1v), Qv)
        q = (kadd(hx, kmul(t, u)), kadd(hy, kmul(t, v)))
        if all(eval_conic(list(co), q) == ZERO for co, ps in cons):
            qs.append(q)
    assert len(qs) == 3, ("expected 3 base points, got", len(qs))
    return qs

# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'instance.json')
    inst = json.load(open(path))
    assert inst.get('format') == 'jet-switch-1'

    print('[*] recovering jets from vellum...')
    jetsA, _ = recover_jets_from_encoding(inst['vellum'])
    print('    points:', len(jetsA))
    print('[*] recovering jets from glass...')
    jetsG, _ = recover_jets_from_encoding(inst['glass'])
    print('    points:', len(jetsG))
    assert len(jetsA) == len(jetsG) == POINTS

    ptsA = list(jetsA.keys())
    ptsG = list(jetsG.keys())

    print('[*] finding 7 conics through the glass points...')
    cons = find_conics(ptsG, want=7)
    assert len(cons) == 7, ("expected 7 conics, got", len(cons))
    print('[*] finding Cremona base points...')
    qs = find_base_points(cons, ptsG)

    # L0 maps e_i -> q_i (columns are homogeneous q_i)
    L0 = [[qs[k][0] for k in range(3)],
          [qs[k][1] for k in range(3)],
          [ONE, ONE, ONE]]
    L0inv = mat_inv(L0)

    # Q = C(L0^{-1}(glass points)) must be a 7-line arrangement
    Qpts = [h_to_aff(apply_cremona_vec(mat_mulvec(L0inv, pt_h(p)))) for p in ptsG]
    Qlines = lines_of_pointset(Qpts)
    Plines = lines_of_pointset(ptsA)
    assert len(Qlines) == 7 and len(Plines) == 7, (len(Qlines), len(Plines))
    print('[*] fitting projectivity R0 from vellum arrangement to Q...')
    D = fit_projectivity(list(Plines.keys()), list(Qlines.keys()))
    assert D is not None, "projectivity fit failed"
    R0 = mat_transpose(mat_inv(D))
    mapped = set(h_to_aff(mat_mulvec(R0, pt_h(p))) for p in ptsA)
    assert mapped == set(Qpts), "R0 does not map P to Q"

    # undo psi = L0 o C o R0 on the glass jets: apply L0^{-1}, C, R0^{-1}
    def to_K_mat(M):
        return [[K(x[0], x[1]) for x in row] for row in M]
    CREMONA = [[K(0), K(0), K(0), K(0), K(1), K(0)],
               [K(0), K(0), K(0), K(1), K(0), K(0)],
               [K(0), K(1), K(0), K(0), K(0), K(0)]]
    L0invK = to_K_mat(L0inv)
    R0invK = to_K_mat(mat_inv(R0))

    print('[*] pulling glass b-jets back to the original chart...')
    b_jets = {}
    for (p, (s, c)) in jetsG.items():
        jet = (k_to_K(kp(p[0])), k_to_K(kp(p[1])), k_to_K(s), k_to_K(c))
        j = ch.transform_jet(jet, L0invK)
        j = ch.transform_quadratic_jet(j, CREMONA)
        j = ch.transform_jet(j, R0invK)
        b_jets[(kp(j[0]), kp(j[1]))] = (kp(j[2]), kp(j[3]))
    assert set(b_jets.keys()) == set(ptsA), "b-jet points do not match vellum points"

    records = []
    slope_bad = 0
    for pt in ptsA:
        key = (kp(pt[0]), kp(pt[1]))
        s_a, c_a = jetsA[pt]
        s_b, c_b = b_jets[key]
        if kp(s_a) != s_b:
            slope_bad += 1
        records.append((k_to_K(kp(pt[0])), k_to_K(kp(pt[1])),
                        k_to_K(ksub(kp(c_b), kp(c_a)))))
    print('    slope mismatches (sanity check):', slope_bad)
    assert slope_bad == 0, "slopes of a- and b-jets disagree"

    key = key_for(records)
    ct = bytes.fromhex(inst['seal']['ciphertext'])
    mac = bytes.fromhex(inst['seal']['mac'])
    good = hmac.digest(key, b'jet-switch/v1/mac/' + ct, 'sha256')
    assert hmac.compare_digest(good, mac), "MAC verification failed"
    pad = hashlib.shake_256(b'jet-switch/v1/pad/' + key).digest(len(ct))
    flag = bytes(a ^ b for a, b in zip(ct, pad))
    print('[+] MAC verified')
    print('[+] flag:', flag.decode(errors='replace'))

if __name__ == '__main__':
    main()
