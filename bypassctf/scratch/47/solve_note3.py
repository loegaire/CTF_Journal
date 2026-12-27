import json, random

def gf2_solve(rows, rhs, ncols):
    """rows: ints bitmask ncols; rhs: ints. Return sol int or None."""
    m = [(rows[i] & ((1 << ncols) - 1), rhs[i] & 1) for i in range(len(rows))]
    nrows = len(m); piv = []; r = 0
    for c in range(ncols):
        pr = next((i for i in range(r, nrows) if (m[i][0] >> c) & 1), None)
        if pr is None: continue
        m[r], m[pr] = m[pr], m[r]
        for i in range(nrows):
            if i != r and ((m[i][0] >> c) & 1):
                m[i] = (m[i][0] ^ m[r][0], m[i][1] ^ m[r][1])
        piv.append(c); r += 1
        if r == nrows: break
    for i in range(r, nrows):
        if m[i][0] == 0 and m[i][1]: return None
    sol = 0
    for i, c in enumerate(piv):
        if m[i][1]: sol |= (1 << c)
    return sol

def solve_note3(obj):
    ev = obj['evidence'][0]['json']
    w = ev['width']; maxf = ev['max_faults_per_output_bit']
    traces = [(a, b) for a, b in ev['traces']]
    n = len(traces)
    full = (1 << w) - 1
    rng = random.Random(2024)
    masks = []; consts = []; inlier_counts = []; error_counts = []
    allmask = (1 << (w + 1)) - 1
    for r in range(w):
        rows = [a | (1 << w) for a, b in traces]
        rhs = [(b >> r) & 1 for a, b in traces]
        best = None
        for _ in range(2000):
            sel = rng.sample(range(n), w + 1)
            sol = gf2_solve([rows[i] for i in sel], [rhs[i] for i in sel], w + 1)
            if sol is None: continue
            mask = sol & full; cst = (sol >> w) & 1
            inl = sum(1 for i in range(n) if ((rows[i] & mask).bit_count() & 1) ^ cst == rhs[i])
            if best is None or inl > best[0]:
                best = (inl, mask, cst)
            if inl >= n - maxf:
                break
        assert best is not None
        inl, mask, cst = best
        assert inl >= n - maxf, (r, inl, n, maxf)
        masks.append(mask); consts.append(cst); inlier_counts.append(inl); error_counts.append(n - inl)
    # Affine map: y_r = parity(masks[r] & x) ^ consts[r]
    # Invert: solve M x = y ^ c
    # Build matrix rows over w unknowns.
    capture = ev['capture']
    out_vals = []
    for y in capture:
        rhs_vec = [( (y >> r) & 1) ^ consts[r] for r in range(w)]
        sol = gf2_solve(masks, rhs_vec, w)
        assert sol is not None, 'non-invertible'
        # verify
        for r in range(w):
            assert (((sol & masks[r]).bit_count() & 1) ^ consts[r]) == ((y >> r) & 1)
        out_vals.append(sol)
    ans = ','.join('%05x' % v for v in out_vals)
    return {
        'masks': masks, 'consts': consts, 'inlier_counts': inlier_counts,
        'error_counts': error_counts, 'recovered': out_vals, 'answer': ans,
    }

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page3.json'))
    res = solve_note3(obj)
    print('error_counts', res['error_counts'])
    print('inlier_counts', res['inlier_counts'])
    print('recovered', res['recovered'])
    print('answer', res['answer'])
