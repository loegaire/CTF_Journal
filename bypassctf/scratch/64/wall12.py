#!/usr/bin/env python3
"""Test whether the text-carrying tiles' seam options assemble into a rectangle."""
import json, itertools, sys

SCR = '/home/thinh/ctf/bypassctf/scratch/64'
t = json.load(open(f'{SCR}/seams_table.json'))

TEXT_TILES = ['9,0', '7,7', '3,9', '3,8', '2,7', '1,5', '5,3', '2,1', '4,7', '2,0', '8,8', '0,2']

def dmap_of(pi):
    inv = [0] * 4
    for v, pv in enumerate(pi): inv[pv] = v
    return tuple(inv[pi[c] ^ 2] for c in range(4))

def cands_for(x, pi):
    inv = [0] * 4
    for v, pv in enumerate(pi): inv[pv] = v
    cells = [(x >> 6) & 3, (x >> 4) & 3, (x >> 2) & 3, x & 3]
    dmap = [inv[pi[c] ^ 2] for c in range(4)]
    out = set()
    for S in range(16):
        v = [dmap[cells[i]] if (S >> i & 1) else cells[i] for i in range(4)]
        out.add((v[0] << 6) | (v[1] << 4) | (v[2] << 2) | v[3])
    return out

def purity(rec, pi):
    n = 0
    for x in rec:
        cs = [chr(y) for y in cands_for(x, pi) if 32 <= y < 127]
        if cs and not any(c.isdigit() for c in cs): n += 1
    return n

def text_options(k):
    """Seam options in the best (text) dmap group."""
    groups = {}
    for u in t[k]['all']:
        dm = dmap_of(u['pi'])
        rec = bytes.fromhex(u['rec'])
        p = purity(rec, u['pi'])
        g = groups.setdefault(dm, {'p': -1, 'seams': set()})
        g['p'] = max(g['p'], p)
        g['seams'].add(tuple(u['seams']))
    best = max(groups.values(), key=lambda g: g['p'])
    return sorted(best['seams'])

opts = {k: text_options(k) for k in TEXT_TILES}
for k in TEXT_TILES:
    print(k, opts[k])

def solve(W, H, tiles, opts):
    cells = [(r, c) for r in range(H) for c in range(W)]
    sols = []
    grid = {}
    used = set()
    def rec(i):
        if i == len(cells):
            sols.append(dict(grid)); return len(sols) >= 3
        r, c = cells[i]
        for k in tiles:
            if k in used: continue
            for tp in opts[k]:
                N, E, S, Ww = tp
                if r == 0 and N != 0: continue
                if r == H - 1 and S != 0: continue
                if c == 0 and Ww != 0: continue
                if c == W - 1 and E != 0: continue
                if (r, c - 1) in grid and grid[(r, c - 1)][1] != Ww: continue
                if (r - 1, c) in grid and grid[(r - 1, c)][2] != N: continue
                grid[(r, c)] = tp; used.add(k)
                if rec(i + 1): return True
                del grid[(r, c)]; used.discard(k)
        return False
    rec(0)
    return sols

for (W, H) in [(4, 3), (3, 4), (6, 2), (2, 6), (12, 1), (1, 12)]:
    sols = solve(W, H, TEXT_TILES, opts)
    print(f'--- {W}x{H}: {len(sols)} solutions (cap 3)')
    for s in sols[:1]:
        for r in range(H):
            print('   ', ' | '.join(f'{k:4s}{s[(r,c)]}' for c in range(W) for k in [None] if False) if False else ' '.join(f'{s[(r,c)]}' for c in range(W)))
