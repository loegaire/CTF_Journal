import json, hashlib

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

def solve_note13(obj):
    ev = obj['evidence'][0]['json']
    p = ev['p']; probes = ev['probes']; target = ev['target']
    rows = []; rhs = []
    for xs, ys in probes:
        assert len(xs) == len(ys)
        R = 0; pow3 = 1
        for i in range(len(xs)):
            # y_i - R_i = a*x_i + b + 3^i * S0
            rows.append([xs[i] % p, 1, pow3])
            rhs.append((ys[i] - R) % p)
            R = (3*R + 5*xs[i] + ys[i]) % p
            pow3 = (pow3 * 3) % p
    sol = gauss_mod(rows, rhs, p)
    assert sol is not None, 'inconsistent linear system'
    a, b, S0 = sol
    # verify all probe equations
    bad = 0
    for xs, ys in probes:
        S = S0
        for x, y in zip(xs, ys):
            if (a*x + b + S) % p != y % p: bad += 1
            S = (3*S + 5*x + y) % p
    assert bad == 0, ('bad probe predictions', bad)
    assert a % p != 0 and b % p != 0
    # invert target
    inva = pow(a, p - 2, p)
    xs_out = []
    S = S0
    for y in target:
        x = ((y - b - S) * inva) % p
        xs_out.append(x)
        S = (3*S + 5*x + y) % p
    msg = bytes(xs_out)
    variants = {'bytes': msg, 'ascii_strip': bytes([x for x in xs_out if x < 128])}
    matched = [k for k, v in variants.items() if hashlib.sha256(v).hexdigest() == ev['answer_sha256']]
    return {'a': a, 'b': b, 'S0': S0, 'xs': xs_out, 'message': msg.decode('latin1'),
            'sha_match': matched, 'expected': ev['answer_sha256']}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page13.json'))
    res = solve_note13(obj)
    print('a,b,S0', res['a'], res['b'], res['S0'])
    print('xs', res['xs'])
    print('msg', repr(res['message']))
    print('sha_match', res['sha_match'])
