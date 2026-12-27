import json, hashlib, random

def gf2_solve_full(rows, rhs, ncols):
    m = [(rows[i] & ((1 << ncols) - 1), rhs[i] & 1) for i in range(len(rows))]
    nr = len(m); piv = []; r = 0
    for c in range(ncols):
        pr = next((i for i in range(r, nr) if (m[i][0] >> c) & 1), None)
        if pr is None: continue
        m[r], m[pr] = m[pr], m[r]
        for i in range(nr):
            if i != r and ((m[i][0] >> c) & 1):
                m[i] = (m[i][0] ^ m[r][0], m[i][1] ^ m[r][1])
        piv.append(c); r += 1
    for i in range(r, nr):
        if m[i][0] == 0 and m[i][1]:
            return None
    if len(piv) < ncols:
        return None
    sol = 0
    for i, c in enumerate(piv):
        if m[i][1]: sol |= (1 << c)
    return sol

def solve_note23(obj):
    ev = obj['evidence'][0]['json']
    probes = ev['probes']; target = ev['target']
    W = 32
    n = len(probes)
    xs = [p[0] for p in probes]; ys = [p[1] for p in probes]
    rng = random.Random(2024)
    rows_all = [x | (1 << W) for x in xs]
    M = []; c = []; inlier_counts = []
    for i in range(W):
        rhs = [(y >> i) & 1 for y in ys]
        best = None
        for trial in range(5000):
            sel = rng.sample(range(n), W + 1)
            sol = gf2_solve_full([rows_all[j] for j in sel], [rhs[j] for j in sel], W + 1)
            if sol is None: continue
            mask = sol & ((1 << W) - 1); cst = (sol >> W) & 1
            inl = sum(1 for j in range(n) if (((xs[j] & mask).bit_count() & 1) ^ cst) == rhs[j])
            if best is None or inl > best[0]:
                best = (inl, mask, cst)
            if inl >= n - 17:
                break
        assert best is not None, ('no solution bit', i)
        inl, mask, cst = best
        M.append(mask); c.append(cst); inlier_counts.append(inl)
    print('inlier counts per bit:', inlier_counts)
    # Validate structure: pairwise row XORs should have weight 2 mostly, and rows are distinct
    rowset = {}; ok = True
    for i in range(W):
        if M[i] in rowset:
            print('duplicate row', i, rowset[M[i]]); ok = False
        rowset[M[i]] = i
    weights = {}
    for i in range(W):
        for j in range(i + 1, W):
            w = (M[i] ^ M[j]).bit_count()
            weights[w] = weights.get(w, 0) + 1
    print('pairwise row XOR weight distribution:', sorted(weights.items())[:10], '...', sorted(weights.items())[-5:])
    # Verify all probes: count mismatches per probe
    bad_probes = []
    for pi in range(n):
        mism = sum(1 for i in range(W) if (((xs[pi] & M[i]).bit_count() & 1) ^ c[i]) != ((ys[pi] >> i) & 1))
        if mism:
            bad_probes.append((pi, mism))
    print('n bad probes', len(bad_probes), 'first few', bad_probes[:20])
    return M, c, inlier_counts, bad_probes, probes, target, xs, ys

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page23.json'))
    solve_note23(obj)

def solve_note23_full(obj):
    ev = obj['evidence'][0]['json']
    W = 32; probes = ev['probes']; target = ev['target']
    M, c, inlier_counts, bad_probes, probes_, target_, xs, ys = solve_note23(obj)
    # Extract common a = majority vector across rows; pi(i) where row differs
    a = 0
    for j in range(W):
        ones = sum(1 for i in range(W) if (M[i] >> j) & 1)
        if ones > W // 2: a |= (1 << j)
    pi = []
    for i in range(W):
        diff = M[i] ^ a
        assert diff.bit_count() == 1, ('not unit diff', i, diff)
        pi.append(diff.bit_length() - 1)
    assert sorted(pi) == list(range(W)), 'not a permutation'
    assert (a.bit_count() % 2) == 0, ('a parity odd -> non-invertible', bin(a).count('1'))
    # Verify forward model on probes
    bad_probes2 = []
    for pi_idx, (x, y) in enumerate(probes):
        parity = (x & a).bit_count() & 1
        pred = 0
        for i in range(W):
            bit = ((x >> pi[i]) & 1) ^ parity ^ c[i]
            pred |= bit << i
        if pred != y:
            bad_probes2.append((pi_idx, (pred ^ y).bit_count()))
    assert len(bad_probes2) == 17 and all(w == 1 for _, w in bad_probes2), bad_probes2
    # Invert targets
    raw = bytearray()
    for y in target:
        # x'_{pi[i]} = y_i ^ c_i
        xprime = 0
        for i in range(W):
            bit = ((y >> i) & 1) ^ c[i]
            xprime |= bit << pi[i]
        p = (xprime & a).bit_count() & 1
        if p: xprime ^= (1 << W) - 1
        x = xprime
        # verify forward
        parity = (x & a).bit_count() & 1
        pred = 0
        for i in range(W):
            pred |= (((x >> pi[i]) & 1) ^ parity ^ c[i]) << i
        assert pred == y
        raw += x.to_bytes(4, 'little')
    raw = bytes(raw)
    stripped = raw.rstrip(b'\x00')
    variants = {'raw': raw, 'stripped': stripped}
    matched = [k for k, v in variants.items() if hashlib.sha256(v).hexdigest() == ev['answer_sha256']]
    return {'a': a, 'pi': pi, 'c': c, 'c_bits': ''.join(map(str, c)), 'bad_probes': bad_probes2,
            'raw': raw, 'stripped': stripped, 'message': stripped.decode('latin1', 'replace'),
            'sha_match': matched, 'expected': ev['answer_sha256']}
