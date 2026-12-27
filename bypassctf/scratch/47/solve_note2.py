import json, random, sys

def solve_note2(obj):
    ev = obj['evidence'][0]['json']
    mod = ev['modulus']; order = ev['order']; traces = ev['traces']
    assert order == 11
    traces = [[v % mod for v in t] for t in traces]
    A = [v % mod for v in ev['terminal_seed']]
    fc = ev['forecast_count']

    def inv(x): return pow(x % mod, mod - 2, mod)

    def gauss(rows, rhs, ncols):
        m = [r[:] + [rhs[i] % mod] for i, r in enumerate(rows)]
        nr = len(m); piv = []; r = 0
        for c in range(ncols):
            pr = next((i for i in range(r, nr) if m[i][c] % mod), None)
            if pr is None: continue
            m[r], m[pr] = m[pr], m[r]
            iv = inv(m[r][c]); m[r] = [(v * iv) % mod for v in m[r]]
            for i in range(nr):
                if i != r and m[i][c] % mod:
                    f = m[i][c]
                    m[i] = [(m[i][j] - f * m[r][j]) % mod for j in range(ncols + 1)]
            piv.append(c); r += 1
            if r == nr: break
        for i in range(r, nr):
            if all(m[i][j] % mod == 0 for j in range(ncols)) and m[i][ncols] % mod:
                return None
        sol = [0] * ncols
        for i, c in enumerate(piv): sol[c] = m[i][ncols] % mod
        return sol

    # Equation at index 11 uses only the 11 exact seeds.
    rows = []; rhs = []
    for t in traces:
        seed = t[:11]
        rows.append(list(reversed(seed)))  # newest-first
        rhs.append(t[11])
    # RANSAC 11 equations
    rng = random.Random(7)
    best = None
    for _ in range(5000):
        sel = rng.sample(range(len(rows)), 11)
        c = gauss([rows[i] for i in sel], [rhs[i] for i in sel], 11)
        if c is None: continue
        # score: trace-wise repair validation
        ok_traces = 0; all_ok = True
        for t in traces:
            w = t[:11][:]
            mism = 0
            for n in range(11, len(t)):
                pred = sum(c[k] * w[-1 - k] for k in range(11)) % mod
                if t[n] % mod != pred:
                    mism += 1
                    w.append(pred)
                else:
                    w.append(t[n] % mod)
            if mism == 1:
                ok_traces += 1
        if ok_traces == len(traces):
            best = c; break
        # also track partial via position-11 fit
        if best is None:
            inl = sum(1 for i in range(len(rows)) if sum(c[k]*rows[i][k] for k in range(11)) % mod == rhs[i])
            best = (c, inl, ok_traces)
    if isinstance(best, tuple):
        raise SystemExit('no exact candidate; best partial: %r ok_traces=%s' % (best[1], best[2]))
    c = best
    # Detailed verification: exactly one mismatch per trace, at position 11..17
    bad_positions = {}
    for ti, t in enumerate(traces):
        w = t[:11][:]; mism = []
        for n in range(11, len(t)):
            pred = sum(c[k]*w[-1-k] for k in range(11)) % mod
            if t[n] % mod != pred:
                mism.append(n); w.append(pred)
            else:
                w.append(t[n] % mod)
        assert len(mism) == 1, (ti, mism)
        bad_positions[ti] = mism[0]
    # Forecast from terminal_seed
    w = [v % mod for v in A]
    fc_vals = []
    for _ in range(fc):
        nxt = sum(c[k]*w[-1-k] for k in range(11)) % mod
        w.append(nxt); fc_vals.append(nxt)
    # sanity: forecasts within field
    answer = ','.join(map(str, c)) + '|' + ','.join(map(str, fc_vals))
    return {
        'coefficients': c, 'bad_positions_hist': {p: sum(1 for v in bad_positions.values() if v == p) for p in set(bad_positions.values())},
        'forecast': fc_vals, 'answer': answer,
    }

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page2.json'))
    res = solve_note2(obj)
    print(json.dumps(res, indent=1))
