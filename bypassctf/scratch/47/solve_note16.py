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

def solve_note16(obj):
    ev = obj['evidence'][0]['json']
    p = ev['p']; probes = ev['probes']; terminal = ev['terminal']
    order = 9
    eqs = []  # (stream_idx, n, row, rhs)
    for si, s in enumerate(probes):
        s = [v % p for v in s]
        for n in range(order, len(s)):
            row = [s[n - 1 - k] for k in range(order)]
            eqs.append((si, n, row, s[n]))
    rng = random.Random(5)
    best = None
    for _ in range(3000):
        sel = rng.sample(range(len(eqs)), order)
        sol = gauss_mod([eqs[i][2] for i in sel], [eqs[i][3] for i in sel], p)
        if sol is None: continue
        inl = sum(1 for (_, _, row, rhs) in eqs if sum(sol[k]*row[k] for k in range(order)) % p == rhs)
        if best is None or inl > best[0]:
            best = (inl, sol)
        if inl == len(eqs) * 11 // 15:
            break
    inl, c = best
    # per-stream classification
    stream_ok = []
    for si, s in enumerate(probes):
        s = [v % p for v in s]
        ok = all(sum(c[k]*s[n-1-k] for k in range(order)) % p == s[n] for n in range(order, len(s)))
        stream_ok.append(ok)
    authentic = [i for i, ok in enumerate(stream_ok) if ok]
    false_streams = [i for i, ok in enumerate(stream_ok) if not ok]
    assert len(authentic) == 11 and len(false_streams) == 4, (authentic, false_streams)
    assert c[-1] != 0, 'oldest-state coefficient zero'
    # Reconstruct the length-120 stream backwards from terminal (last 24 values)
    inv_c8 = pow(c[-1], p - 2, p)
    seq = [v % p for v in terminal]  # s[96..119]
    # Backward: given window ending at n, compute s[n-9]
    # We'll prepend values.
    back = seq[:]
    # current known: back covers positions [len_known_start .. 119]
    # At each step, the last 9 known values (positions k..k+8) allow computing position k-1?
    # Recurrence at n = k+8: s[k+8] = sum_{j=0..8} c_j s[k+7-j]; solve s[k-1]? Let's index:
    # We know s[n-1..n-9] and s[n]; to get s[n-9] need equation at n using s[n-8..n]? Wait:
    # s[n] = c0*s[n-1] + ... + c8*s[n-9]. Unknown is s[n-9] = (s[n] - sum_{j=0..7} c_j s[n-1-j]) / c8.
    # To step back from known tail s[96..119], for n=119 we need s[118..110] (known, since >=96) -> get s[110].
    # Then n=118 needs s[117..109] (109 not yet computed!) Hmm careful: n=118's unknown is s[109], and needs s[117..110]; we have 110 computed. So order n descending works:
    # n=119 -> s[110]; n=118 -> s[109]; n=117 -> s[108]; ... yes because for n=118, s[117..110] all known (110 computed at n=119).
    s = {}
    for i, v in enumerate(seq):
        s[96 + i] = v
    for n in range(119, 9 - 1, -1):
        # compute s[n-9]
        rhs = s[n]
        for j in range(8):
            rhs = (rhs - c[j] * s[n - 1 - j]) % p
        s[n - 9] = rhs * inv_c8 % p
    first9 = [s[i] for i in range(9)]
    assert all(i in s for i in range(120))
    # verify forward recurrence over full reconstructed stream
    for n in range(9, 120):
        assert sum(c[k]*s[n-1-k] for k in range(9)) % p == s[n]
    ans = ','.join(map(str, first9))
    sha_ok = hashlib.sha256(ans.encode()).hexdigest() == ev['answer_sha256']
    # alternative: trivial first nine of terminal
    ans_alt = ','.join(map(str, terminal[:9]))
    sha_alt = hashlib.sha256(ans_alt.encode()).hexdigest() == ev['answer_sha256']
    return {'coeffs': c, 'authentic': authentic, 'false_streams': false_streams,
            'first9': first9, 'answer': ans, 'sha_ok': sha_ok,
            'trivial_first9': terminal[:9], 'sha_alt': sha_alt,
            'n_inliers': inl, 'total_eqs': len(eqs)}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page16.json'))
    res = solve_note16(obj)
    print('coeffs', res['coeffs'])
    print('authentic', res['authentic'])
    print('false', res['false_streams'])
    print('inliers', res['n_inliers'], 'of', res['total_eqs'])
    print('first9', res['first9'])
    print('answer', res['answer'])
    print('sha_ok', res['sha_ok'], 'sha_alt', res['sha_alt'])
