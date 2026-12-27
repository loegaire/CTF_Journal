#!/usr/bin/env python3
"""Page 8: invertible circular-convolution kernel over F257; recover kernel, deconvolve target."""
import json, os, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))

def solve_mod(A, b, p, n):
    """Least-squares-free exact solve of overdetermined system mod p (n unknowns)."""
    # Gaussian elimination on augmented matrix; return solution or None
    M = [[v % p for v in row] + [bb % p] for row, bb in zip(A, b)]
    rows = len(M)
    r = 0
    piv = []
    for col in range(n):
        sel = None
        for i in range(r, rows):
            if M[i][col] % p:
                sel = i; break
        if sel is None:
            continue
        M[r], M[sel] = M[sel], M[r]
        inv = pow(M[r][col], -1, p)
        M[r] = [(v * inv) % p for v in M[r]]
        for i in range(rows):
            if i != r and M[i][col] % p:
                f = M[i][col]
                M[i] = [(M[i][j] - f * M[r][j]) % p for j in range(n + 1)]
        piv.append(col); r += 1
        if r == rows:
            break
    # check consistency
    for i in range(r, rows):
        if all(M[i][j] % p == 0 for j in range(n)) and M[i][n] % p != 0:
            return None
    if len(piv) < n:
        return None
    x = [0] * n
    for i, col in enumerate(piv):
        x[col] = M[i][n] % p
    # verify all equations
    for row, bb in zip(A, b):
        if sum(a * xx for a, xx in zip(row, x)) % p != bb % p:
            return None
    return x

def inv_matrix(M, p):
    n = len(M)
    A = [[M[i][j] % p for j in range(n)] + [1 if i == j else 0 for j in range(n)] for i in range(n)]
    for col in range(n):
        sel = None
        for i in range(col, n):
            if A[i][col] % p:
                sel = i; break
        if sel is None:
            raise ValueError('singular')
        A[col], A[sel] = A[sel], A[col]
        inv = pow(A[col][col], -1, p)
        A[col] = [(v * inv) % p for v in A[col]]
        for i in range(n):
            if i != col and A[i][col] % p:
                f = A[i][col]
                A[i] = [(A[i][j] - f * A[col][j]) % p for j in range(2*n)]
    return [row[n:] for row in A]

def main():
    p = json.load(open(os.path.join(HERE, 'page8.json')))
    ev = {e['name']: e for e in p['evidence']}
    O = ev['observations.json']['json']
    mod = O['p']; probes = O['probes']; target = O['target']
    L = len(probes[0][0])
    print('p', mod, 'nprobes', len(probes), 'L', L, 'target', len(target), 'x', len(target[0]))
    # y[i] = sum_j k[j] * x[(i-j) mod L]
    A_all = []; b_all = []
    for x, y in probes:
        for i in range(L):
            A_all.append([x[(i - j) % L] for j in range(L)])
            b_all.append(y[i])
    k = solve_mod(A_all, b_all, mod, L)
    print('kernel k:', k)
    # build circulant transform matrix C: y = C x
    C = [[k[(i - j) % L] for j in range(L)] for i in range(L)]
    # verify kernel against one probe
    x0, y0 = probes[0]
    pred = [sum(C[i][j] * x0[j] for j in range(L)) % mod for i in range(L)]
    print('probe0 reproduce:', pred == [v % mod for v in y0])
    Cinv = inv_matrix(C, mod)
    vals = []
    for yrow in target:
        x = [sum(Cinv[i][j] * yrow[j] for j in range(L)) % mod for i in range(L)]
        vals.extend(x)
    print('decoded vals:', vals)
    while vals and vals[-1] == 0:
        vals.pop()
    msg = bytes(vals).decode('ascii')
    h = hashlib.sha256(msg.encode()).hexdigest()
    print('msg:', msg)
    print('sha256:', h, 'expected', O['answer_sha256'], 'match', h == O['answer_sha256'])
    if h == O['answer_sha256']:
        print('ANSWER:', msg)
        json.dump({'answer': msg, 'kernel': k}, open(os.path.join(HERE, 'page8_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
