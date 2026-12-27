import json, hashlib

def gf2_solve_u(rows, rhs, ncols):
    """rows: list of int bitmasks (ncols bits), rhs list of 0/1. Return (sol, rank) or None."""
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
    sol = 0
    for i, c in enumerate(piv):
        if m[i][1]: sol |= (1 << c)
    return sol, r

def features_and_names(x, i):
    """Feature bits over lower bits < i: [1] then x_0..x_{i-1} then pair products (a<b<i)."""
    names = ['const']
    feats = [1]
    for j in range(i):
        names.append('x%d' % j); feats.append((x >> j) & 1)
    pairs = []
    for a in range(i):
        for b in range(a + 1, i):
            names.append('x%d*x%d' % (a, b))
            feats.append(((x >> a) & 1) & ((x >> b) & 1))
            pairs.append((a, b))
    return feats, names, pairs

def solve_note8(obj):
    ev = obj['evidence'][0]['json']
    w = ev['width']; probes = ev['probes']; targets = ev['target']
    models = []
    for i in range(w):
        names = None; rows = []; rhs = []
        # build feature layout once
        _, names, pairs = features_and_names(0, i)
        ncols = len(names)
        for inp, out in probes:
            feats, _, _ = features_and_names(inp, i)
            m = 0
            for b, v in enumerate(feats):
                if v: m |= (1 << b)
            rows.append(m)
            rhs.append(((out >> i) & 1) ^ ((inp >> i) & 1))
        res = gf2_solve_u(rows, rhs, ncols)
        assert res is not None, ('inconsistent', i)
        sol, rank = res
        # verify fit & structure
        quad_idx = [k for k in range(1 + i, ncols) if (sol >> k) & 1]
        lin = [k - 1 for k in range(1, 1 + i) if (sol >> k) & 1]
        cst = sol & 1
        if i >= 2:
            assert len(quad_idx) == 1, (i, [names[k] for k in quad_idx])
        else:
            assert len(quad_idx) == 0, i
        models.append({'const': cst, 'lin': lin, 'quad': [pairs[k - (1 + i)] for k in quad_idx],
                       'full_sol': sol, 'ncols': ncols, 'rank': rank})
    # invert targets
    def apply_low(i, x):
        m = models[i]
        v = m['const']
        for j in m['lin']:
            v ^= (x >> j) & 1
        for a, b in m['quad']:
            v ^= ((x >> a) & 1) & ((x >> b) & 1)
        return v
    recovered = []
    for y in targets:
        x = 0
        for i in range(w):
            yi = (y >> i) & 1
            xi = yi ^ apply_low(i, x)
            assert xi in (0, 1)
            x |= xi << i
        # verify forward
        for i in range(w):
            outb = ((x >> i) & 1) ^ apply_low(i, x)
            assert outb == ((y >> i) & 1)
        recovered.append(x)
    # Packing: 24-bit little endian, trailing zero
    raw = b''.join(x.to_bytes(3, 'little') for x in recovered)
    variants = {
        'raw': raw,
        'strip_trailing_zero': raw.rstrip(b'\x00'),
        'strip_one_trailing_zero': raw[:-1] if raw.endswith(b'\x00') else raw,
    }
    target_sha = ev['answer_sha256']
    matched = None; matched_bytes = None
    for name, b in variants.items():
        if hashlib.sha256(b).hexdigest() == target_sha:
            matched = name; matched_bytes = b; break
    # Also try alternate byte conventions
    if matched is None:
        for conv_name, b in {
            'be': b''.join(x.to_bytes(3, 'big') for x in recovered),
            'be_strip': b''.join(x.to_bytes(3, 'big') for x in recovered).rstrip(b'\x00'),
        }.items():
            if hashlib.sha256(b).hexdigest() == target_sha:
                matched = conv_name; matched_bytes = b; break
    assert matched_bytes is not None, 'no byte-packing variant matched answer_sha256'
    message = matched_bytes.decode('latin1')
    return {
        'models_summary': [{'i': i, 'const': m['const'], 'lin': m['lin'], 'quad': m['quad'], 'rank': m['rank'], 'ncols': m['ncols']} for i, m in enumerate(models)],
        'recovered_ints': recovered, 'raw_hex': raw.hex(), 'raw_repr': repr(raw),
        'sha_matched': matched, 'target_sha256': target_sha,
        'message': message, 'answer': message,
    }

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page8.json'))
    res = solve_note8(obj)
    print('sha matched:', res['sha_matched'])
    print('recovered_ints:', res['recovered_ints'])
    print('raw hex:', res['raw_hex'])
    print('raw repr:', res['raw_repr'])
    for m in res['models_summary']:
        print(m)
