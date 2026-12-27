#!/usr/bin/env python3
"""The Brick Tax (BypassCTF 64) — end-to-end solve from the aligned layers.

Inputs (in scratch/64): nR.npy (353x353 2-bit green-red diff), A_aligned.npy (aligned B layer).
Outputs: prints the flag; writes wall_solution.json, tiling_moves.pkl, plaintext.bin.
"""
import sys, json, pickle, hashlib, hmac, zlib
sys.path.insert(0, '/home/thinh/.local/lib/python3.14/site-packages')
import numpy as np
import itertools

SCR = '/home/thinh/ctf/bypassctf/scratch/64'
CB = [0, 3, 5, 6, 8, 11, 13, 14, 17]
DPOS = [2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14]
NMS = ['id', 'r90', 'r180', 'r270', 'fh', 'fv', 'tp', 'at']


def d4(nm, x, y):
    M = 23
    return {'id': (x, y), 'r90': (M - y, x), 'r180': (M - x, M - y), 'r270': (y, M - x),
            'fh': (M - x, y), 'fv': (x, M - y), 'tp': (y, x), 'at': (M - y, M - x)}[nm]


def enc15(v):
    w = [0] * 15
    for i, p in enumerate(DPOS):
        w[p] = (v >> i) & 1
    for pp in (0, 1, 3, 7):
        par = 0
        for q in DPOS:
            if (q + 1) & (pp + 1):
                par ^= w[q]
        w[pp] = par
    return w


CODE = {c: enc15(c) for c in CB}
CORN = [(1, 1, 3), (22, 1, 2), (22, 22, 1), (1, 22, 0)]
EDGES = [('N', [(x, 0) for x in range(4, 19)]), ('E', [(23, y) for y in range(4, 19)]),
         ('S', [(x, 23) for x in range(4, 19)]), ('W', [(0, y) for y in range(4, 19)])]
FRAME = np.ones((24, 24), bool)
FRAME[4:20, 4:20] = False
for (x, y) in [(1, 1), (22, 1), (22, 22), (1, 22)]:
    FRAME[y, x] = False
FRAME[0, 4:19] = FRAME[23, 4:19] = FRAME[4:19, 0] = FRAME[4:19, 23] = False


def hd(a, b):
    return sum(x != y for x, y in zip(a, b))


def core_rm(tr):
    out = []
    for y in range(4, 20):
        for x in range(4, 20, 4):
            v = [int(tr[y, x + i]) for i in range(4)]
            out.append((v[0] << 6) | (v[1] << 4) | (v[2] << 2) | v[3])
    return out


def decode_stones(Y):
    stones = {}
    for r in range(10):
        for c in range(10):
            S = Y[72 + 24 * r:96 + 24 * r, 56 + 24 * c:80 + 24 * c]
            vals = S[FRAME]
            k = int(np.bincount(vals.ravel(), minlength=4).argmax())
            chosen = None
            for nm in NMS:
                for pi in itertools.permutations(range(4)):
                    if pi[0] != k:
                        continue
                    inv = [0] * 4
                    for i, v in enumerate(pi):
                        inv[v] = i
                    f = [inv[pi[x] ^ 2] for x in range(4)]
                    amb = (pi[1] == (pi[0] ^ 2))
                    tr = np.zeros((24, 24), int)
                    for y in range(24):
                        for x in range(24):
                            ox, oy = d4(nm, x, y)
                            tr[y, x] = inv[int(S[oy, ox])]
                    cbad = 0
                    ok = True
                    for cx, cy, v in CORN:
                        t = int(tr[cy, cx])
                        if t == v:
                            continue
                        if t == f[v]:
                            cbad += 1
                            continue
                        ok = False
                        break
                    if not ok:
                        continue
                    sets = []
                    for name, cells in EDGES:
                        trs = [int(tr[cy, cx]) for cx, cy in cells]
                        if amb:
                            bits = [1 if t == 1 else 0 for t in trs]
                        else:
                            bits = []
                            for t in trs:
                                if t in (0, f[0]):
                                    bits.append(0)
                                elif t in (1, f[1]):
                                    bits.append(1)
                                else:
                                    ok = False
                                    break
                            if not ok:
                                break
                        ds = sorted((hd(bits, CODE[x]), x) for x in CB)
                        md = ds[0][0]
                        if md > 2:
                            ok = False
                            break
                        sets.append(tuple(sorted(x for d, x in ds if d == md)))
                    if not ok or tuple(sets) == ((0,), (0,), (0,), (0,)):
                        continue
                    if cbad == 0:
                        core = core_rm(tr)
                        chosen = dict(nm=nm, pi=list(pi), sets=[list(s) for s in sets],
                                      serial=(core[0] << 8) | core[1],
                                      costs=[(core[2 + 2 * i] << 8) | core[3 + 2 * i] for i in range(4)],
                                      core=core)
                        break
                if chosen:
                    break
            stones[f'{r},{c}'] = chosen
    return stones


def solve_wall(stones):
    opts = {k: tuple(frozenset(s) for s in r['sets']) for k, r in stones.items()}
    keys = list(opts.keys())
    # Text-chain prefix (rows 0-1 and start of row 2) read from the receipt JSON.
    prefix = ['9,9', '2,1', '4,4', '9,0', '3,7', '0,4', '3,8', '0,2', '7,1', '5,3',
              '9,6', '7,2', '2,0', '1,5', '2,2', '7,7', '3,9', '8,8', '4,7', '2,7',
              '3,0', '0,8']
    grid = [None] * 100
    for i, k in enumerate(prefix):
        grid[i] = k
    used = set(prefix)
    sol = [None]

    def inter(a, b):
        return not a.isdisjoint(b)

    def check(g):
        stream = b''.join(bytes(stones[k]['core'][10:64]) for k in g)
        if int.from_bytes(stream[:2], 'big') != 3435:
            return None
        try:
            return json.loads(stream[2:2 + 3435].decode('ascii'))
        except Exception:
            return None

    def dfs(pos):
        if sol[0] is not None:
            return
        if pos == 100:
            if check(grid) is not None:
                sol[0] = list(grid)
            return
        R, C = divmod(pos, 10)
        above = grid[pos - 10] if R > 0 else None
        left = grid[pos - 1] if C > 0 else None
        for k in keys:
            if k in used:
                continue
            SN, SE, SS, SW = opts[k]
            if R == 0:
                if 0 not in SN:
                    continue
            elif not inter(SN, opts[above][2]):
                continue
            if C == 0:
                if 0 not in SW:
                    continue
            elif not inter(SW, opts[left][1]):
                continue
            if C == 9 and 0 not in SE:
                continue
            if R == 9 and 0 not in SS:
                continue
            grid[pos] = k
            used.add(k)
            dfs(pos + 1)
            used.discard(k)
            grid[pos] = None

    dfs(len(prefix))
    wall = [sol[0][R * 10:(R + 1) * 10] for R in range(10)]
    return wall, opts


def wall_seams(wall, opts):
    seams = {}
    for r in range(10):
        for c in range(10):
            k = wall[r][c]
            for name, pos, idx in (('N', (r - 1, c), 0), ('W', (r, c - 1), 3)):
                if pos[0] < 0 or pos[1] < 0:
                    seams[(r, c, name)] = 0
                else:
                    nk = wall[pos[0]][pos[1]]
                    inter = set(opts[k][idx]) & set(opts[nk][2 if name == 'N' else 1])
                    seams[(r, c, name)] = next(iter(inter))
            if r == 9:
                seams[(r, c, 'S')] = 0
            if c == 9:
                seams[(r, c, 'E')] = 0
    return seams


def solve_tiling(stones, wall, seams):
    data = {}
    for r in range(10):
        for c in range(10):
            rr = stones[wall[r][c]]
            data[(r, c)] = dict(serial=rr['serial'], costs=rr['costs'])

    def hinfo(r, c):
        a, b = data[(r, c)], data[(r, c + 1)]
        sid = CB.index(seams[(r, c + 1, 'W')])
        return (a['costs'][3] + b['costs'][1],
                (sid * (r + 1) + 3 * (c + 1) + 1) % 11,
                ((a['serial'] ^ b['serial']) + sid * (c + 1) + 7 * r) % 7)

    def vinfo(r, c):
        a, b = data[(r, c)], data[(r + 1, c)]
        sid = CB.index(seams[(r + 1, c, 'N')])
        return (a['costs'][2] + b['costs'][0],
                (sid * (r + 1) + 3 * (c + 1) + 7) % 11,
                ((a['serial'] ^ b['serial']) + sid * (c + 1) + 7 * r) % 7)

    def enc(m, v, s, t):
        return m | (v << 10) | (s << 15) | (t << 19)

    def dec(k):
        return k & 1023, (k >> 10) & 31, (k >> 15) & 15, (k >> 19) & 7

    cur = {0: 0}
    layers = []  # each layer: (sorted keys array, costs array) after processing cell pos
    for pos in range(100):
        r, c = divmod(pos, 10)
        nd = {}
        for key, cost in cur.items():
            m, v, s, t = dec(key)
            if m & 1:
                nk = enc(m >> 1, v, s, t)
                if cost < nd.get(nk, 1 << 60):
                    nd[nk] = cost
                continue
            if c < 9 and not (m & 2):
                pc, sc, st = hinfo(r, c)
                nk = enc((m >> 1) | 1, v, (s + sc) % 11, (t + st) % 7)
                if cost + pc < nd.get(nk, 1 << 60):
                    nd[nk] = cost + pc
            if r < 9 and v < 24:
                pc, sc, st = vinfo(r, c)
                nk = enc((m >> 1) | (1 << 9), v + 1, (s + sc) % 11, (t + st) % 7)
                if cost + pc < nd.get(nk, 1 << 60):
                    nd[nk] = cost + pc
        cur = nd
        ka = np.array(sorted(nd.keys()), dtype=np.int64)
        ca = np.array([nd[k] for k in ka], dtype=np.int64)
        layers.append((ka, ca))

    final = enc(0, 24, 7, 3)
    mincost = int(layers[-1][1][np.searchsorted(layers[-1][0], final)])
    print('min cost', mincost)
    # backtrack
    curk = final
    curcost = mincost
    moves = []

    def lk(li, key):
        if li < 0:
            return 0 if key == enc(0, 0, 0, 0) else None
        ka, ca = layers[li]
        j = np.searchsorted(ka, key)
        if j < len(ka) and ka[j] == key:
            return int(ca[j])
        return None

    for pos in range(99, -1, -1):
        r, c = divmod(pos, 10)
        km, v, sm, tm = dec(curk)
        got = None
        if (km & 512) == 0:
            nk = enc((km << 1) | 1, v, sm, tm)
            pc = lk(pos - 1, nk)
            if pc is not None and pc == curcost:
                got = ('skip', nk, pc)
        if got is None and (km & 1) == 1 and (km & 512) == 0:
            pcost, sc, st = hinfo(r, c)
            nk = enc((km & ~1) << 1, v, (sm - sc) % 11, (tm - st) % 7)
            pc = lk(pos - 1, nk)
            if pc is not None and pc + pcost == curcost:
                got = ('R', nk, pc)
        if got is None and (km & 512) and v >= 1:
            pcost, sc, st = vinfo(r, c)
            nk = enc((km & ~(1 << 9)) << 1, v - 1, (sm - sc) % 11, (tm - st) % 7)
            pc = lk(pos - 1, nk)
            if pc is not None and pc + pcost == curcost:
                got = ('D', nk, pc)
        assert got is not None, (pos, dec(curk))
        moves.append((pos, got[0]))
        curk, curcost = got[1], got[2]
    moves.reverse()
    return moves, data


def envelope(material, ciphertext, expect_sha):
    key = hashlib.sha256(material.encode()).digest()
    ks = b''.join(hmac.new(key, i.to_bytes(4, 'big'), hashlib.sha256).digest()
                  for i in range((len(ciphertext) + 31) // 32))
    pt = bytes(a ^ b for a, b in zip(ciphertext, ks))
    assert hashlib.sha256(pt).hexdigest() == expect_sha
    return pt


def main():
    nR = np.load(f'{SCR}/nR.npy').astype(int) % 4
    A = np.load(f'{SCR}/A_aligned.npy').astype(int) % 4
    Y = (A ^ nR) % 4

    stones = decode_stones(Y)
    assert all(stones.values())
    print('stones decoded:', len(stones))

    wall, opts = solve_wall(stones)
    for row in wall:
        print(' '.join(f'{k:>4}' for k in row))
    serials = [stones[wall[r][c]]['serial'] for r in range(10) for c in range(10)]
    wh = hashlib.sha256(json.dumps(serials, separators=(',', ':')).encode()).hexdigest()
    print('wall_sha256', wh)

    seams = wall_seams(wall, opts)
    moves, data = solve_tiling(stones, wall, seams)
    pickle.dump(moves, open(f'{SCR}/tiling_moves.pkl', 'wb'))
    json.dump(wall, open(f'{SCR}/wall_solution.json', 'w'))

    # envelope 1
    stream = b''.join(bytes(stones[wall[r][c]]['core'][10:64]) for r in range(10) for c in range(10))
    L = int.from_bytes(stream[:2], 'big')
    j = json.loads(stream[2:2 + L].decode('ascii'))
    dominoes = []
    for pos, mv in moves:
        r, c = divmod(pos, 10)
        if mv == 'R':
            a, b = data[(r, c)], data[(r, c + 1)]
            sv = seams[(r, c + 1, 'W')]
        elif mv == 'D':
            a, b = data[(r, c)], data[(r + 1, c)]
            sv = seams[(r + 1, c, 'N')]
        else:
            continue
        dominoes.append([r, c, mv, a['serial'], b['serial'], CB.index(sv)])
    material = json.dumps(dominoes, separators=(',', ':'))
    pt = envelope(material, bytes.fromhex(j['sealed']['ciphertext']), j['sealed']['sha256'])
    assert hashlib.sha256(material.encode()).hexdigest() and wh == j['wall_sha256']
    payload = zlib.decompress(pt)
    p2 = json.loads(payload.decode())
    print('stage-2 ones/residue/ub:', p2['ones'], p2['residue'], p2['upper_bound'],
          'obs', len(p2['observations']))
    open(f'{SCR}/plaintext.bin', 'wb').write(payload)

    # stage 2: MILP
    from scipy.optimize import milp, LinearConstraint, Bounds
    from scipy.sparse import lil_matrix
    obs = p2['observations']
    N, E = 50, len(obs)
    nvar = N + E + 1
    kidx = N + E
    rows, lb, ub = [], [], []
    rows.append({i: 1 for i in range(N)})
    lb.append(p2['ones'])
    ub.append(p2['ones'])
    rows.append({**{i: i + 1 for i in range(N)}, kidx: -17})
    lb.append(p2['residue'])
    ub.append(p2['residue'])
    for e, (i, j, p, w) in enumerate(obs):
        y = N + e
        rows += [{y: 1, i: -1, j: -1}, {y: 1, i: 1, j: 1}, {y: 1, i: -1, j: 1}, {y: 1, i: 1, j: -1}]
        lb += [-np.inf, -np.inf, 0, 0]
        ub += [0, 2, np.inf, np.inf]
    c = np.zeros(nvar)
    for e, (i, j, p, w) in enumerate(obs):
        c[N + e] += w if p == 0 else -w
    const = sum(w for (_, _, p, w) in obs if p == 1)
    A = lil_matrix((len(rows), nvar))
    for ri, row in enumerate(rows):
        for j, val in row.items():
            A[ri, j] = val
    res = milp(c=c, constraints=LinearConstraint(A.tocsr(), np.array(lb), np.array(ub)),
               integrality=np.ones(nvar), bounds=Bounds(np.zeros(nvar), np.array([1] * N + [1] * E + [60])))
    x = np.round(res.x[:N]).astype(int)
    dis = sum(w for (i, j, p, w) in obs if (x[i] ^ x[j]) != p)
    print('stage-2 disagreement', dis, 'ones', x.sum(), 'residue', sum((i + 1) * x[i] for i in range(N)) % 17)
    material2 = '[' + ','.join(str(int(v)) for v in x) + ']'
    pt2 = envelope(material2, bytes.fromhex(p2['sealed']['ciphertext']), p2['sealed']['sha256'])
    print('FLAG:', pt2.decode())


if __name__ == '__main__':
    main()
