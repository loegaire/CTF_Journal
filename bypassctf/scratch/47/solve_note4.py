import json, itertools, random

def poly_interp(xs, ys, p):
    """Return coefficients of unique poly of degree < len(xs) through points, via Newton/Lagrange."""
    n = len(xs)
    # Lagrange -> coefficients constant-first
    coeffs = [0]*n
    for i in range(n):
        # basis poly product_{j != i} (x - xs[j]) / (xs[i]-xs[j])
        basis = [1]
        denom = 1
        for j in range(n):
            if j == i: continue
            # multiply by (x - xs[j])
            new = [0]*(len(basis)+1)
            for k, c in enumerate(basis):
                new[k] = (new[k] - c*xs[j]) % p
                new[k+1] = (new[k+1] + c) % p
            basis = new
            denom = denom * (xs[i]-xs[j]) % p
        scale = ys[i] * pow(denom, p-2, p) % p
        for k, c in enumerate(basis):
            coeffs[k] = (coeffs[k] + c*scale) % p
    return coeffs

def poly_eval(coeffs, x, p):
    r = 0
    for c in reversed(coeffs):
        r = (r*x + c) % p
    return r

def ransac_poly(xs, ys, deg, p, good_expected, rng, trials=20000):
    n = len(xs)
    best = None
    for _ in range(trials):
        sel = rng.sample(range(n), deg+1)
        c = poly_interp([xs[i] for i in sel], [ys[i] for i in sel], p)
        inl = [i for i in range(n) if poly_eval(c, xs[i], p) == ys[i]]
        if best is None or len(inl) > len(best[1]):
            best = (c, inl)
        if len(inl) >= good_expected:
            break
    return best

def factor_poly(coeffs, p):
    """Not needed; use pairwise evaluation method."""
    return None

def solve_note4(obj, affine_tag_from_x=True):
    b = obj['evidence'][0]['json']; m = obj['evidence'][1]['json']
    lo, hi = b['prime_interval']
    def is_prime(n):
        if n < 2: return False
        i = 2
        while i*i <= n:
            if n % i == 0: return False
            i += 1
        return True
    # 1. prime via register tests
    primes = [q for q in range(lo, hi+1) if is_prime(q)]
    scores = []
    for q in primes:
        ok = sum(1 for a, bb, c, res in b['register_tests'] if (a*bb+c-res) % q == 0)
        scores.append((ok, q))
    scores.sort(reverse=True)
    ok, p = scores[0]
    assert ok == len(b['register_tests']) - b['register_faults'], scores[:3]
    # 2. affine relabeling from tag calibration
    cal = [(x % p, t % p) for x, t in b['tag_calibration']]
    from collections import Counter
    cands = Counter()
    for i, j in itertools.combinations(range(len(cal)), 2):
        x1, t1 = cal[i]; x2, t2 = cal[j]
        dx = (x2-x1) % p
        if dx == 0: continue
        g = (t2-t1) * pow(dx, p-2, p) % p
        if g == 0: continue
        h = (t1 - g*x1) % p
        cands[(g, h)] += 1
    (g_cal, h_cal), _ = cands.most_common(1)[0]
    inl_cal = sum(1 for x, t in cal if (g_cal*x+h_cal) % p == t)
    assert inl_cal == len(cal) - b['tag_faults']
    # Interpretations:
    #  A) tag = g_cal * x + h_cal  => x = inv(g_cal)*(tag - h_cal)
    #  B) x = g_cal * tag + h_cal  (i.e., calibration pairs are (tag, x)?) alternative
    if affine_tag_from_x:
        g, h = g_cal, h_cal
        invg = pow(g, p-2, p)
        xs_row = [(invg*(r['tag'] - h)) % p for r in m['rows']]
        answer_gain, answer_bias = g, h
    else:
        # calibration was fit tag = g_cal*x+h_cal but interpret x = g_cal*tag+h_cal
        xs_row = [(g_cal*r['tag'] + h_cal) % p for r in m['rows']]
        # then mapping tag -> x has gain g_cal bias h_cal; equivalently tag = invg*(x-h)
        answer_gain, answer_bias = pow(g_cal, p-2, p), (-h_cal*pow(g_cal, p-2, p)) % p

    rows = m['rows']
    n = len(rows)
    deg = m['degree']
    ncorrupt = m['corrupted_pairs']
    s_vals = [(u+v) % p for u, v in (r['pair'] for r in rows)]
    q_vals = [(u*v) % p for u, v in (r['pair'] for r in rows)]
    rng = random.Random(99)
    good_expected = n - ncorrupt
    S, inl_s = ransac_poly(xs_row, s_vals, deg, p, good_expected, rng, trials=30000)
    assert len(inl_s) == good_expected, ('S inliers', len(inl_s), good_expected)
    good = inl_s
    # P degree 2*deg = 16 over good rows
    P, inl_p = ransac_poly([xs_row[i] for i in good], [q_vals[i] for i in good], 2*deg, p, good_expected, rng, trials=30000)
    assert len(inl_p) == good_expected, ('P inliers', len(inl_p))
    # also verify all rows not in good fail P (corrupted have wrong product)
    bad = [i for i in range(n) if i not in good]
    assert len(bad) == ncorrupt
    for i in bad:
        assert poly_eval(P, xs_row[i], p) != q_vals[i], 'bad row matches P?'
    # Recover f, g from unordered pairs using 9 good rows.
    sel = good[:deg+1]
    pairs = [rows[i]['pair'] for i in sel]
    xs_sel = [xs_row[i] for i in sel]
    f_candidates = []
    for bits in range(1 << (deg+1)):
        ys = [pairs[i][(bits >> i) & 1] % p for i in range(deg+1)]
        cand = poly_interp(xs_sel, ys, p)
        # check all good rows: cand(x) in pair and g=S-cand matches the other
        okc = True
        for i in good:
            fx = poly_eval(cand, xs_row[i], p)
            u, v = rows[i]['pair']
            if not ((fx == u % p and (poly_eval(S, xs_row[i], p) - fx) % p == v % p) or
                    (fx == v % p and (poly_eval(S, xs_row[i], p) - fx) % p == u % p)):
                okc = False; break
        if okc:
            g_poly = [(S[k] - cand[k]) % p for k in range(deg+1)]
            f_candidates.append((cand, g_poly))
    # dedupe
    uniq = []
    for cand, gpoly in f_candidates:
        key = (tuple(cand), tuple(gpoly))
        if key not in [u[0] for u in uniq]:
            uniq.append((key, cand, gpoly))
    assert len(uniq) >= 1, 'no polynomial pair found'
    # choose pair
    cand, gpoly = uniq[0][1], uniq[0][2]
    # validate both polys against all good rows
    for i in good:
        u, v = rows[i]['pair']
        fx = poly_eval(cand, xs_row[i], p); gx = poly_eval(gpoly, xs_row[i], p)
        assert {fx, gx} == {u % p, v % p}
    # leading coefficients distinct
    assert cand[deg] != gpoly[deg]
    if tuple(cand) <= tuple(gpoly):
        f_poly, g_poly = cand, gpoly
    else:
        f_poly, g_poly = gpoly, cand
    bad_x = sorted(xs_row[i] for i in bad)
    answer = ('%d,%d,%d|' % (p, answer_gain, answer_bias) +
              ','.join(map(str, f_poly)) + '|' +
              ','.join(map(str, g_poly)) + '|' +
              ','.join(map(str, bad_x)))
    return {
        'prime': p, 'gain': answer_gain, 'bias': answer_bias,
        'f': f_poly, 'g': g_poly, 'bad_rows_idx': bad, 'bad_x': bad_x,
        'S': S, 'P': P, 'n_solutions': len(uniq), 'answer': answer,
        'cal_inliers': inl_cal,
    }

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page4.json'))
    res = solve_note4(obj, affine_tag_from_x=True)
    print(json.dumps({k: v for k, v in res.items() if k not in ('S','P')}, indent=1))
