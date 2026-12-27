#!/usr/bin/env python3
"""Page 17: degree-7 polynomial stripes over F257, 2 corrupt + 1 missing per group."""
import json, os, base64, struct, itertools, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
P = 257
DEG = 7
NCOEF = DEG + 1  # 8
NCOL = 20

def gauss_mod(A, b, p):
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
            return None
        A[col], A[piv] = A[piv], A[col]
        inv = pow(A[col][col], -1, p)
        A[col] = [(v * inv) % p for v in A[col]]
        for i in range(n):
            if i != col and A[i][col] % p:
                f = A[i][col]
                A[i] = [(A[i][j] - f * A[col][j]) % p for j in range(2*n)]
    return [row[n:] for row in A]

def main():
    p = json.load(open(os.path.join(HERE, 'page17.json')))
    ev = {e['name']: e for e in p['evidence']}
    shards = []
    for name, e in ev.items():
        if not name.startswith('shards/'):
            continue
        raw = base64.b64decode(e['base64'])
        tag = raw[:10].decode()
        x = raw[10]
        vals = list(struct.unpack('>20H', raw[11:51]))
        shards.append(dict(id=name[7:-4], tag=tag, x=x, vals=vals))
    from collections import defaultdict
    groups = defaultdict(list)
    for s in shards:
        groups[s['tag']].append(s)
    print('groups', len(groups), 'shards', len(shards))
    blocks = {}
    bad_ids = []
    for tag, members in sorted(groups.items()):
        n = len(members)
        xs = [m['x'] for m in members]
        # Precompute Vandermonde inverse for each 8-subset
        found = None
        for sub in itertools.combinations(range(n), NCOEF):
            V = [[pow(xs[k], d, P) for d in range(NCOEF)] for k in sub]
            Vinv = inv_mod_matrix(V, P)
            if Vinv is None:
                continue
            # coefficients for all columns: C[d][c]
            C = [[0]*NCOL for _ in range(NCOEF)]
            for c in range(NCOL):
                y = [members[k]['vals'][c] % P for k in sub]
                for d in range(NCOEF):
                    C[d][c] = sum(Vinv[d][t] * y[t] for t in range(NCOEF)) % P
            # evaluate at all members, count full matches
            good = []
            for k in range(n):
                x = xs[k]
                pred = [sum(C[d][c] * pow(x, d, P) for d in range(NCOEF)) % P for c in range(NCOL)]
                if pred == [v % P for v in members[k]['vals']]:
                    good.append(k)
            if len(good) >= n - 2:
                found = (C, good, sub)
                break
        assert found is not None, tag
        C, good, sub = found
        bad = [k for k in range(n) if k not in good]
        # verify corrupt shards differ in every column
        for k in bad:
            x = xs[k]
            pred = [sum(C[d][c] * pow(x, d, P) for d in range(NCOEF)) % P for c in range(NCOL)]
            diffcols = sum(pred[c] != members[k]['vals'][c] % P for c in range(NCOL))
            assert diffcols == NCOL, (tag, members[k]['id'], diffcols)
        print(tag, 'good', len(good), 'bad', [members[k]['id'] for k in bad],
              'all coeffs <256:', all(C[d][c] < 256 for d in range(NCOEF) for c in range(NCOL)))
        bad_ids += [members[k]['id'] for k in bad]
        # concatenate rows: 8 rows of 20 bytes, constant first
        block = bytes(C[d][c] for d in range(NCOEF) for c in range(NCOL))
        blocks[tag] = block
    print('total bad ids', len(bad_ids))
    # Inspect blocks
    for tag in blocks:
        b = blocks[tag]
        print('TAG', tag, 'block hex head', b[:24].hex(), 'ascii head', b[:40])
        print('   as repr:', repr(b))
    # Save for next step
    json.dump({'blocks': {k: v.hex() for k, v in blocks.items()}, 'bad_ids': sorted(bad_ids)},
              open(os.path.join(HERE, 'page17_blocks.json'), 'w'), indent=1)
    # Assemble frames: [index:u8][len:u8][chars][crc32:u32be][zero padding]
    chunks = {}
    for tag, b in blocks.items():
        idx = b[0]; length = b[1]
        text = b[2:2+length]
        crc = int.from_bytes(b[2+length:6+length], 'big')
        pad = b[6+length:]
        assert (zlib.crc32(b[:2+length]) & 0xffffffff) == crc, tag
        assert set(pad) <= {0}, tag
        chunks[idx] = text.decode('ascii')
    assert sorted(chunks) == list(range(len(chunks))), sorted(chunks)
    msg = ''.join(chunks[i] for i in range(len(chunks)))
    ans = msg + '|' + ','.join(sorted(bad_ids))
    print('assembled %d chunks, message len %d, bad ids %d' % (len(chunks), len(msg), len(bad_ids)))
    print('ANSWER:', ans)
    json.dump({'answer': ans, 'msg': msg, 'bad': sorted(bad_ids)},
              open(os.path.join(HERE, 'page17_answer.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
