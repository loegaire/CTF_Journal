import json, hashlib

def solve_note11(obj):
    ev = obj['evidence'][0]['json']
    probes = ev['probes']; target = ev['target']
    # Nibble convention: L=high nibble, R=low nibble (validated: 0 conflicts).
    F = {}; G = {}
    for p, c in probes:
        L, R = p >> 4, p & 15
        Lc, Rc = c >> 4, c & 15
        f = L ^ Lc
        g = R ^ Rc
        if R in F: assert F[R] == f
        F[R] = f
        if Lc in G: assert G[Lc] == g
        G[Lc] = g
    assert len(F) == 16 and len(G) == 16
    Ftab = [F[i] for i in range(16)]
    Gtab = [G[i] for i in range(16)]
    # Forward verify probes: L' = L ^ F(R); R' = R ^ G(L')
    for p, c in probes:
        L, R = p >> 4, p & 15
        Lp = L ^ Ftab[R]
        Rp = R ^ Gtab[Lp]
        assert ((Lp << 4) | Rp) == c
    # Invert target ciphertext byte: R = R' ^ G(L'); L = L' ^ F(R)
    out = []
    for c in target:
        Lc, Rc = c >> 4, c & 15
        R = Rc ^ Gtab[Lc]
        L = Lc ^ Ftab[R]
        out.append((L << 4) | R)
    msg = bytes(out)
    sha_ok = hashlib.sha256(msg).hexdigest() == ev['answer_sha256']
    return {'F': Ftab, 'G': Gtab, 'message': msg.decode('latin1'), 'sha_ok': sha_ok,
            'answer': msg.decode('latin1')}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page11.json'))
    res = solve_note11(obj)
    print('F', res['F'])
    print('G', res['G'])
    print('message', res['message'])
    print('sha_ok', res['sha_ok'])
