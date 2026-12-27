import json, itertools, random, zlib, sys
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/47')
P = 31

def inv(a): return pow(a % P, P-2, P)

def gauss(mat, rhs, ncols):
    """Solve linear system over F31. mat: list of rows (len ncols), rhs: vector. Return solution or None."""
    m = [row[:] + [rhs[i] % P] for i, row in enumerate(mat)]
    nrows = len(m); piv = []
    r = 0
    for c in range(ncols):
        pr = None
        for i in range(r, nrows):
            if m[i][c] % P:
                pr = i; break
        if pr is None:
            continue
        m[r], m[pr] = m[pr], m[r]
        iv = inv(m[r][c])
        m[r] = [(v * iv) % P for v in m[r]]
        for i in range(nrows):
            if i != r and m[i][c] % P:
                f = m[i][c]
                m[i] = [(m[i][j] - f * m[r][j]) % P for j in range(ncols+1)]
        piv.append(c); r += 1
        if r == nrows: break
    # check consistency
    for i in range(r, nrows):
        if all(m[i][j] % P == 0 for j in range(ncols)) and m[i][ncols] % P:
            return None
    sol = [0]*ncols
    for i, c in enumerate(piv):
        sol[c] = m[i][ncols] % P
    return sol

def solve_affine(samples):
    """samples: list of (stimulus[6], canonical[6]). Fit canonical = A*stimulus + b.
    Return (A, b, inlier_indices)."""
    n = len(samples)
    # RANSAC: for each output row, fit with 7 points (stimulus augmented with 1)
    A = [[None]*6 for _ in range(6)]
    b = [None]*6
    # find common consensus set: pick random pairs until one gives consistent A,b
    rng = random.Random(12345)
    idxs = list(range(n))
    best = None
    for _ in range(10000):
        sel = rng.sample(idxs, 7)
        M = [samples[i][0][:] + [1] for i in sel]
        A_try = []; b_try = []; ok = True
        for row in range(6):
            rhs = [samples[i][1][row] for i in sel]
            sol = gauss(M, rhs, 7)
            if sol is None:
                ok = False; break
            A_try.append(sol[:6]); b_try.append(sol[6])
        if not ok: continue
        # count full-sample inliers
        inl = []
        for i in idxs:
            x, y = samples[i]
            pred = [(sum(A_try[r][j]*x[j] for j in range(6)) + b_try[r]) % P for r in range(6)]
            if pred == [v % P for v in y]:
                inl.append(i)
        if best is None or len(inl) > len(best[2]):
            best = (A_try, b_try, inl)
            if len(inl) == n - 9:
                break
    return best

def invert_matrix(A):
    n = 6
    aug = [A[i][:] + [1 if i == j else 0 for j in range(n)] for i in range(n)]
    r = 0
    for c in range(n):
        pr = None
        for i in range(r, n):
            if aug[i][c] % P: pr = i; break
        assert pr is not None, "singular"
        aug[r], aug[pr] = aug[pr], aug[r]
        iv = inv(aug[r][c])
        aug[r] = [(v*iv) % P for v in aug[r]]
        for i in range(n):
            if i != r and aug[i][c] % P:
                f = aug[i][c]
                aug[i] = [(aug[i][j] - f*aug[r][j]) % P for j in range(2*n)]
        r += 1
    return [row[n:] for row in aug]

def solve_note1(obj):
    cal = obj['evidence'][0]['json']; cap = obj['evidence'][1]['json']
    assert cal['modulus'] == P
    # 1. Determine export permutation by majority of label pairs.
    from collections import Counter
    perms = []
    for l in cal['channel_labels']:
        c, e = l['canonical'], l['exported']
        perm = []
        for v in e:
            idxs = [k for k, x in enumerate(c) if x == v]
            perm.append(idxs[0] if len(idxs) == 1 else None)
        if None in perm or len(set(perm)) != 6:
            perms.append(None)
        else:
            perms.append(tuple(perm))
    cnt = Counter(p for p in perms if p is not None)
    export_perm, votes = cnt.most_common(1)[0]
    assert votes == len(cal['channel_labels']) - cal['label_faults'], (votes, cnt)
    bad_labels = [i for i, p in enumerate(perms) if p != export_perm]
    assert len(bad_labels) == cal['label_faults']
    inv_perm = [0]*6
    for j, k in enumerate(export_perm):
        inv_perm[k] = j
    def unpermute(exported):
        return [exported[inv_perm[k]] % P for k in range(6)]
    def permute(canonical):
        return [canonical[export_perm[j]] % P for j in range(6)]
    # 2. Fit affine map robustly.
    samples = []
    for s in cal['samples']:
        stim = [v % P for v in s['stimulus']]
        canon = unpermute([v % P for v in s['exported']])
        samples.append((stim, canon))
    A, b, inliers = solve_affine(samples)
    n = len(samples)
    outliers = [i for i in range(n) if i not in inliers]
    assert len(outliers) == cal['sample_faults'], (len(outliers), len(inliers))
    damaged_ids = sorted(cal['samples'][i]['id'] for i in outliers)
    Ainv = invert_matrix(A)
    # 3. Decode capture chain.
    alphabet = cap['alphabet']
    fb = [v % P for v in cap['initial_feedback']]
    prev = fb
    symbols = []
    for blk in cap['blocks']:
        canon = unpermute([v % P for v in blk])
        # canon = A*(plain + prev) + b
        diff = [(canon[r] - b[r]) % P for r in range(6)]
        z = [sum(Ainv[r][j]*diff[j] for j in range(6)) % P for r in range(6)]  # plain + prev
        plain = [(z[r] - prev[r]) % P for r in range(6)]
        symbols.extend(plain)
        prev = canon
    msg = ''.join(alphabet[v] for v in symbols)
    crc = zlib.crc32(msg.encode()) & 0xffffffff
    assert crc == cap['crc32'], (crc, cap['crc32'])
    answer = msg + '|' + ','.join(damaged_ids)
    return {
        'export_perm': list(export_perm), 'bad_labels_idx': bad_labels,
        'A': A, 'b': b, 'inliers': [cal['samples'][i]['id'] for i in inliers],
        'damaged_ids': damaged_ids, 'message': msg, 'crc_ok': crc == cap['crc32'],
        'answer': answer,
    }

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page1.json'))
    res = solve_note1(obj)
    print(json.dumps(res, indent=1))
