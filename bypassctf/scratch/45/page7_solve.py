#!/usr/bin/env python3
"""Page 7: recover invertible affine map over F257 from noisy probes, invert target -> ASCII message."""
import json, os, hashlib, random
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
P = 257

def gauss_mod(A, b, p):
    """Solve square linear system mod p. A: n x n, b: n. Returns list or None."""
    n = len(A)
    M = [[x % p for x in A[i]] + [b[i] % p] for i in range(n)]
    for col in range(n):
        piv = None
        for i in range(col, n):
            if M[i][col] % p:
                piv = i; break
        if piv is None:
            return None
        M[col], M[piv] = M[piv], M[col]
        inv = pow(M[col][col], -1, p)
        M[col] = [(v * inv) % p for v in M[col]]
        for i in range(n):
            if i != col and M[i][col] % p:
                f = M[i][col]
                M[i] = [(M[i][j] - f * M[col][j]) % p for j in range(n + 1)]
    return [M[i][n] % p for i in range(n)]

def inv_mod_matrix(M, p):
    n = len(M)
    A = [[M[i][j] % p for j in range(n)] + [1 if i == j else 0 for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = None
        for i in range(col, n):
            if A[i][col] % p:
                piv = i; break
        if piv is None:
            raise ValueError('singular')
        A[col], A[piv] = A[piv], A[col]
        inv = pow(A[col][col], -1, p)
        A[col] = [(v * inv) % p for v in A[col]]
        for i in range(n):
            if i != col and A[i][col] % p:
                f = A[i][col]
                A[i] = [(A[i][j] - f * A[col][j]) % p for j in range(2*n)]
    return [row[n:] for row in A]

def main():
    p = json.load(open(os.path.join(HERE, 'page7.json')))
    ev = {e['name']: e for e in p['evidence']}
    O = ev['observations.json']['json']
    mod = O['p']
    probes = O['probes']
    target = O['target']
    print('p', mod, 'nprobes', len(probes), 'input len', len(probes[0][0]), 'output len', len(probes[0][1]),
          'target', len(target), 'x', len(target[0]))
    n = len(probes[0][0])  # 6
    rng = random.Random(42)
    # recover per output coordinate j: unknown vector length n+1 (m[0..n-1], b)
    rows = []
    for probe in probes:
        x, y = probe
        rows.append((x, y))
    M = [[0]*n for _ in range(n)]
    bias = [0]*n
    bad_cells = []
    for j in range(n):
        best = None
        for it in range(20000):
            idx = rng.sample(range(len(rows)), n + 1)
            A = [[rows[i][0][k] for k in range(n)] + [1] for i in idx]
            b = [rows[i][1][j] for i in idx]
            sol = gauss_mod(A, b, mod)
            if sol is None:
                continue
            inl = [i for i in range(len(rows))
                   if (sum(sol[k] * rows[i][0][k] for k in range(n)) + sol[n]) % mod == rows[i][1][j] % mod]
            if best is None or len(inl) > len(best[0]):
                best = (inl, sol)
                if len(inl) >= len(rows) - 5:
                    break
        inl, sol = best
        print('row', j, 'inliers', len(inl), 'of', len(rows), 'sol', sol)
        M[j] = sol[:n]; bias[j] = sol[n]
        for i in range(len(rows)):
            if i not in set(inl):
                bad_cells.append((i, j))
    print('bad cells:', bad_cells, 'count', len(bad_cells))
    # verify uniqueness: try all rows equations with some
    # invert affine map: x = Minv (y - bias)
    Minv = inv_mod_matrix(M, mod)
    def inv_map(y):
        z = [(y[j] - bias[j]) % mod for j in range(n)]
        return [sum(Minv[i][j] * z[j] for j in range(n)) % mod for i in range(n)]
    def fwd_map(x):
        return [(sum(M[j][i] * x[i] for i in range(n)) + bias[j]) % mod for j in range(n)]

    flat = [v for row in target for v in row]
    for name, fn in (('inverse', inv_map), ('forward', fwd_map)):
        vals = []
        for r in range(len(target)):
            vals.extend(fn(target[r]))
        print(name, 'vals:', vals)
        # try ASCII: values <256; find trailing zero padding
        trimmed = list(vals)
        while trimmed and trimmed[-1] == 0:
            trimmed.pop()
        try:
            msg = bytes(trimmed).decode('ascii')
            ok_ascii = True
        except Exception:
            msg = None; ok_ascii = False
        print('  ascii?', ok_ascii, 'raw:', bytes([v & 0xff for v in vals]))
        if msg is not None:
            h = hashlib.sha256(msg.encode()).hexdigest()
            print('  msg:', msg[:200])
            print('  sha256:', h, 'expected', O['answer_sha256'], 'match', h == O['answer_sha256'])
            if h == O['answer_sha256']:
                print('ANSWER:', msg)
                json.dump({'answer': msg, 'M': M, 'bias': bias, 'Minv': Minv, 'bad_cells': bad_cells},
                          open(os.path.join(HERE, 'page7_answer.json'), 'w'), indent=1)
    return

if __name__ == '__main__':
    main()
