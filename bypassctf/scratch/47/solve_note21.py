import json, hashlib

def tonelli(n, p):
    n %= p
    if n == 0: return 0
    if pow(n, (p - 1) // 2, p) != 1: return None
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    q = p - 1; s = 0
    while q % 2 == 0:
        q //= 2; s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m = s; c = pow(z, q, p); t = pow(n, q, p); r = pow(n, (q + 1) // 2, p)
    while t != 1:
        i = 0; t2 = t
        while t2 != 1:
            t2 = t2 * t2 % p; i += 1
        b = pow(c, 1 << (m - i - 1), p)
        r = r * b % p
        c = b * b % p
        t = t * c % p
        m = i
    return r

def solve_note21(obj):
    ev = obj['evidence'][0]['json']
    rows = ev['rows']
    residues = []
    for row in rows:
        p, s, q, a, b, qtag, ctag = row
        D = (s*s - 4*q) % p
        sqrtD = tonelli(D, p)
        assert sqrtD is not None, ('non-residue', p)
        inv2 = pow(2, p - 2, p)
        roots = {((s + sqrtD) * inv2) % p, ((s - sqrtD) * inv2) % p}
        good_q = [r for r in roots if (a*r*r + b*r) % p == qtag % p]
        good_c = [r for r in roots if (r**3 + 3*r + 5) % p == ctag % p]
        assert len(good_q) == 1 and len(good_c) == 1, (p, roots, good_q, good_c)
        assert good_q == good_c, (p, good_q, good_c)
        residues.append((good_q[0], p))
    # CRT
    M = 1; X = 0
    for r, p in residues:
        t = (r - X) % p * pow(M % p, p - 2, p) % p
        X += M * t
        M *= p
    assert 0 <= X < (1 << 105), ('X too large', X.bit_length())
    ans = str(X)
    sha_ok = hashlib.sha256(ans.encode()).hexdigest() == ev['answer_sha256']
    return {'X': X, 'bitlen': X.bit_length(), 'modulus_bits': M.bit_length(),
            'residues': residues, 'answer': ans, 'sha_ok': sha_ok}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page21.json'))
    res = solve_note21(obj)
    print('bitlen', res['bitlen'], 'modulus_bits', res['modulus_bits'])
    print('residues', res['residues'])
    print('X', res['X'])
    print('sha_ok', res['sha_ok'])
