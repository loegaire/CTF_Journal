#!/usr/bin/env python3
"""Page 2: recover 9-tap filter + bias with 9 corrupted calibration readings, invert rotated ring."""
import json, os, random, zlib, itertools

HERE = os.path.dirname(os.path.abspath(__file__))

def load():
    p = json.load(open(os.path.join(HERE, 'page2.json')))
    ev = {e['name']: e for e in p['evidence']}
    cal = ev['impulse-calibration.json']['json']
    ring = ev['shuffled-ring.json']['json']
    return cal, ring

def solve_linear(A, b):
    """Gaussian elimination with Fractions; returns list or None if singular."""
    from fractions import Fraction
    n = len(A)
    M = [[Fraction(v) for v in A[i]] + [Fraction(b[i])] for i in range(n)]
    for col in range(n):
        piv = None
        for i in range(col, n):
            if M[i][col] != 0:
                piv = i; break
        if piv is None:
            return None
        M[col], M[piv] = M[piv], M[col]
        inv = 1 / M[col][col]
        M[col] = [v * inv for v in M[col]]
        for i in range(n):
            if i != col and M[i][col] != 0:
                f = M[i][col]
                M[i] = [M[i][j] - f * M[col][j] for j in range(n + 1)]
    return [M[i][n] for i in range(n)]

def ransac(cal):
    trials = cal['trials']
    n = len(trials)
    # unknowns: h[1..8], bias (h[0]=1)
    rows, rhs = [], []
    for x, y in trials:
        rows.append([x[d] for d in range(1, 9)] + [1])
        rhs.append(y - x[0])
    good_needed = n - cal['faults']
    cr_lo, cr_hi = cal['coefficient_range']
    br_lo, br_hi = cal['bias_range']
    rng = random.Random(12345)
    best = None
    for it in range(20000):
        idxs = rng.sample(range(n), 9)
        sol = solve_linear([rows[i] for i in idxs], [rhs[i] for i in idxs])
        if sol is None:
            continue
        # require near-integer within range
        if not all(abs(v.denominator) == 1 for v in sol):
            continue
        vals = [int(v) for v in sol]
        h = [1] + vals[:8]
        bias = vals[8]
        if not (cr_lo <= min(h) and max(h) <= cr_hi and br_lo <= bias <= br_hi):
            continue
        inl = [i for i in range(n) if bias + sum(h[d] * trials[i][0][d] for d in range(9)) == trials[i][1]]
        if best is None or len(inl) > len(best[0]):
            best = (inl, h, bias)
            if len(inl) >= good_needed:
                break
    return best

def main():
    cal, ring = load()
    inl, h, bias = ransac(cal)
    n = len(cal['trials'])
    print('inliers', len(inl), '/', n, 'faults expected', cal['faults'])
    print('h (newest-first):', h, 'bias', bias)
    assert len(inl) == n - cal['faults'], (len(inl), n)
    hist = ring['history_oldest_first']
    samples = ring['samples']
    crc_target = ring['message_crc32']
    N = len(samples)
    print('history', hist, 'N', N, 'crc_target', crc_target)

    def invert(yseq):
        x = list(hist)  # oldest -> newest, x[-8..-1]
        out = []
        for y in yseq:
            # y = bias + h[0]*x_new + sum_{d=1..8} h[d]*x[t-d]
            # x[t-d] for d=1..8 are the last 8 values in x (newest first order)
            acc = bias + h[0] * 0
            # newest previous is x[-1] (d=1), etc.
            for d in range(1, 9):
                acc += h[d] * x[-d]
            xn = y - acc  # since h[0]=1
            x.append(xn)
            out.append(xn)
        return out

    hits = []
    for r in range(N):
        yseq = samples[r:] + samples[:r]  # rotation: start at r
        x = invert(yseq)
        if all(0 <= v < 128 for v in x):
            msg = bytes(x)
            if zlib.crc32(msg) & 0xffffffff == crc_target:
                hits.append((r, msg))
                print('CRC HIT rotation', r, msg)
    if not hits:
        # also try other rotation direction
        for r in range(N):
            yseq = samples[::-1]
            yseq = yseq[r:] + yseq[:r]
            x = invert(yseq)
            if all(0 <= v < 128 for v in x):
                msg = bytes(x)
                if zlib.crc32(msg) & 0xffffffff == crc_target:
                    hits.append((r, msg))
                    print('CRC HIT rev rotation', r, msg)
    print('hits:', len(hits))
    for r, msg in hits:
        coeff = ','.join(str(v) for v in h) + ',' + str(bias)
        ans = msg.decode('ascii') + '|' + coeff
        print('ANSWER:', ans)
        json.dump({'answer': ans, 'rotation': r, 'msg': msg.decode(), 'h': h, 'bias': bias},
                  open(os.path.join(HERE, 'page2_answer.json'), 'w'))
    return hits

if __name__ == '__main__':
    main()
