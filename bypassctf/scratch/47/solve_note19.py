import json, zlib

def gf2_solve_full(rows, rhs, ncols):
    """Solve GF(2) system; return (sol_bits, rank) or None if inconsistent.
    sol_bits: int with a particular solution."""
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

def solve_note19(obj):
    ev = obj['evidence'][0]['json']
    w = ev['width']; checksum = ev['checksum']
    n = w * w
    known = {int(k): v % 2 for k, v in ev['known'].items()}
    unknown_idx = [i for i in range(n) if i not in known]
    pos = {v: j for j, v in enumerate(unknown_idx)}
    rows = []; rhs = []
    for par in ev['parities']:
        cells = par['cells']; pv = par['parity'] % 2
        row = 0; r = pv
        for c in cells:
            if c in known:
                r ^= known[c]
            else:
                row ^= (1 << pos[c])
        rows.append(row); rhs.append(r)
    res = gf2_solve_full(rows, rhs, len(unknown_idx))
    assert res is not None, 'inconsistent parity system'
    sol, rank = res
    assert rank == len(unknown_idx), ('rank', rank, 'unknowns', len(unknown_idx))
    img = [known.get(i, 0) for i in range(n)]
    for j, idx in enumerate(unknown_idx):
        img[idx] = (sol >> j) & 1
    # verify all parities
    for par in ev['parities']:
        v = 0
        for c in par['cells']: v ^= img[c]
        assert v == par['parity'] % 2
    bits = ''.join(str(b) for b in img)
    crc = zlib.crc32(bits.encode()) & 0xffffffff
    assert crc == checksum, (crc, checksum)
    return {'width': w, 'known_count': len(known), 'unknown_count': len(unknown_idx),
            'rank': rank, 'bits': bits, 'crc_ok': crc == checksum, 'answer': bits}

if __name__ == '__main__':
    obj = json.load(open('/home/thinh/ctf/bypassctf/scratch/47/page19.json'))
    res = solve_note19(obj)
    print('n', res['known_count'], res['unknown_count'], 'rank', res['rank'], 'crc_ok', res['crc_ok'])
    b = res['bits']
    for i in range(0, 169, 13):
        print(b[i:i+13])
    print('answer', b)
