#!/usr/bin/env python3
"""Recompute seams with nearest-codebook decode (dist<=2); tabulate per-tile seam tuples."""
import sys, json
from itertools import permutations
import numpy as np
from PIL import Image

SCR = '/home/thinh/ctf/bypassctf/scratch/64'
PNG = '/home/thinh/ctf/bypassctf/artifacts/extracted/64/The_Brick_Tax.png'

a = np.array(Image.open(PNG).convert('RGB'))
b = a.reshape(353, 6, 353, 6, 3)
nR = ((b[:, :, :, :, 1] - b[:, :, :, :, 0]) // 2)[:, 0, :, 0]
A = np.load(f'{SCR}/A_aligned.npy')
D = ((A - nR) % 4).astype(np.int8)

M = 23
NAMES = ['id', 'r90', 'r180', 'r270', 'fh', 'fv', 'tp', 'at']
def d4(nm, x, y):
    return {'id': (x, y), 'r90': (M - y, x), 'r180': (M - x, M - y), 'r270': (y, M - x),
            'fh': (M - x, y), 'fv': (x, M - y), 'tp': (y, x), 'at': (M - y, M - x)}[nm]

CORNERS = [((1, 1), 3), ((22, 1), 2), ((22, 22), 1), ((1, 22), 0)]
EDGES = {
    'N': [(4 + i, 0) for i in range(15)],
    'E': [(23, 4 + i) for i in range(15)],
    'S': [(4 + i, 23) for i in range(15)],
    'W': [(0, 4 + i) for i in range(15)],
}
CB = [0, 3, 5, 6, 8, 11, 13, 14, 17]
DPOS = [2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14]

def enc(data):
    w = 0
    for k, p in enumerate(DPOS):
        if (data >> k) & 1: w |= 1 << p
    for j, p in enumerate((0, 1, 3, 7)):
        par = 0
        for i in range(15):
            if i != p and ((i + 1) & (1 << j)): par ^= (w >> i) & 1
        if par: w |= 1 << p
    return w

CODES = {c: enc(c) for c in CB}
def seam_cb(w):
    """Return (value, dist) nearest codebook entry with dist<=2, else None."""
    best = None
    for c, cw in CODES.items():
        d = bin(w ^ cw).count('1')
        if d <= 2 and (best is None or d < best[1] or (d == best[1] and c < best[0])):
            best = (c, d)
    return best

def core_rm(tr):
    out = bytearray()
    for y in range(4, 20):
        for x in range(4, 20, 4):
            v = [int(tr[y, x + i]) for i in range(4)]
            out.append((v[0] << 6) | (v[1] << 4) | (v[2] << 2) | v[3])
    return bytes(out)

def stone(r, c):
    return D[72 + 24 * r:72 + 24 * r + 24, 56 + 24 * c:56 + 24 * c + 24]

def readings(t):
    for nm in NAMES:
        obs_at = {}
        for (x, y), v in CORNERS:
            ox, oy = d4(nm, x, y)
            obs_at[v] = int(t[oy, ox])
        for pi in permutations(range(4)):
            dmg = 0; good = True
            for v in range(4):
                o = obs_at[v]; pv = pi[v]
                if o == pv: continue
                if o == (pv ^ 2): dmg += 1; continue
                good = False; break
            if not good or dmg > 2: continue
            inv = [0] * 4
            for v, pv in enumerate(pi): inv[pv] = v
            yield nm, pi, dmg, inv

def untr(t, nm, inv):
    tr = np.zeros((24, 24), dtype=np.int8)
    for y in range(24):
        for x in range(24):
            ox, oy = d4(nm, x, y)
            tr[y, x] = inv[int(t[oy, ox])]
    return tr

if __name__ == '__main__':
    table = {}
    for r in range(10):
        for c in range(10):
            t = stone(r, c)
            if not t.any(): continue
            rows = []
            for nm, pi, dmg, inv in readings(t):
                tr = untr(t, nm, inv)
                sm = []
                ok = True
                tot = 0
                for e in 'NESW':
                    bits = [1 if int(tr[y, x]) == 1 else 0 for (x, y) in EDGES[e]]
                    w = sum(bt << i for i, bt in enumerate(bits))
                    res = seam_cb(w)
                    if res is None: ok = False; break
                    sm.append(res[0]); tot += res[1]
                if not ok: continue
                core = core_rm(tr)
                rows.append(dict(nm=nm, pi=list(pi), dmg=dmg, seams=sm, sdist=tot,
                                 serial=int.from_bytes(core[0:2], 'big'),
                                 costs=[int.from_bytes(core[2 + 2 * i:4 + 2 * i], 'big') for i in range(4)],
                                 rec=core[10:64].hex()))
            # distinct seam tuples
            uniq = {}
            for x in rows:
                k = tuple(x['seams'])
                if k not in uniq: uniq[k] = x
            table[f'{r},{c}'] = dict(n=len(rows), uniq=list(uniq.values()), all=rows)
    json.dump(table, open(f'{SCR}/seams_table.json', 'w'))
    for k, v in table.items():
        print(k, 'readings', v['n'], 'distinct seams', len(v['uniq']))
        for u in v['uniq']:
            print('    seams', u['seams'], 'nm', u['nm'], 'pi', u['pi'], 'dmg', u['dmg'], 'sdist', u['sdist'], 'serial', u['serial'])
