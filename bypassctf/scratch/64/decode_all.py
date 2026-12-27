#!/usr/bin/env python3
"""Decode The Brick Tax stones: enumerate readings, word-DP decode damaged receipts."""
import sys, json, math
from itertools import permutations
import numpy as np
from PIL import Image

PNG = sys.argv[1] if len(sys.argv) > 1 else '/home/thinh/ctf/bypassctf/artifacts/extracted/64/The_Brick_Tax.png'
SCR = '/home/thinh/ctf/bypassctf/scratch/64'

a = np.array(Image.open(PNG).convert('RGB'))
b = a.reshape(353, 6, 353, 6, 3)
nR = ((b[:, :, :, :, 1] - b[:, :, :, :, 0]) // 2)[:, 0, :, 0]
A = np.load(f'{SCR}/A_aligned.npy')
D = ((A - nR) % 4).astype(np.int8)

M = 23
NAMES = ['id', 'r90', 'r180', 'r270', 'fh', 'fv', 'tp', 'at']

def d4(nm, x, y):
    if nm == 'id': return (x, y)
    if nm == 'r90': return (M - y, x)
    if nm == 'r180': return (M - x, M - y)
    if nm == 'r270': return (y, M - x)
    if nm == 'fh': return (M - x, y)
    if nm == 'fv': return (x, M - y)
    if nm == 'tp': return (y, x)
    if nm == 'at': return (M - y, M - x)
    raise ValueError(nm)

CORNERS = [((1, 1), 3), ((22, 1), 2), ((22, 22), 1), ((1, 22), 0)]
EDGE_N = [(4 + i, 0) for i in range(15)]
EDGE_E = [(23, 4 + i) for i in range(15)]
EDGE_S = [(4 + i, 23) for i in range(15)]
EDGE_W = [(0, 4 + i) for i in range(15)]

def hamming_decode15(bits):
    w = 0
    for i, bt in enumerate(bits):
        if bt: w |= 1 << i
    s = 0
    for j, p in enumerate((0, 1, 3, 7)):
        par = 0
        for i in range(15):
            if (i + 1) & (1 << j): par ^= (w >> i) & 1
        if par: s |= 1 << j
    if s: w ^= 1 << (s - 1)
    val = 0
    for k, p in enumerate([2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14]):
        if (w >> p) & 1: val |= 1 << k
    return val

CODEBOOK = [0, 3, 5, 6, 8, 11, 13, 14, 17]

def seam_of(tr, edge):
    bits = [1 if int(tr[y, x]) == 1 else 0 for (x, y) in edge]
    return hamming_decode15(bits)

def core_rm(tr):
    out = bytearray()
    for y in range(4, 20):
        for x in range(4, 20, 4):
            v = [int(tr[y, x + i]) for i in range(4)]
            out.append((v[0] << 6) | (v[1] << 4) | (v[2] << 2) | v[3])
    return bytes(out)

# ---------- word list ----------
words = set()
for line in open('/usr/share/dict/linux.words'):
    w = line.strip().lower()
    if w.isalpha(): words.add(w)
prefixes = set()
for w in words:
    for i in range(1, len(w) + 1): prefixes.add(w[:i])
print('words', len(words), file=sys.stderr)

# ---------- candidate sets per byte (depends on pi) ----------
def byte_cands(obs_byte, pi, inv):
    cells = [(obs_byte >> 6) & 3, (obs_byte >> 4) & 3, (obs_byte >> 2) & 3, obs_byte & 3]
    # damaged true cell value for untransformed observed cell c: inv[pi[c]^2]
    dmap = [inv[pi[c] ^ 2] for c in range(4)]
    out = set()
    for S in range(16):
        v = [dmap[cells[i]] if (S >> i & 1) else cells[i] for i in range(4)]
        out.add((v[0] << 6) | (v[1] << 4) | (v[2] << 2) | v[3])
    return out

def word_dp(candsets):
    """candsets: list of sets of raw byte values. Return (score, text)."""
    n = len(candsets)
    chars = [set(chr(x) for x in cs if 32 <= x < 127) for cs in candsets]
    dp = [-10**9] * (n + 1); dp[0] = 0
    back = [None] * (n + 1)
    for i in range(n):
        if dp[i] < 0: continue
        # separator (any non-alpha printable)
        if any(not c.isalpha() for c in chars[i]):
            sep = sorted(c for c in chars[i] if not c.isalpha())[0]
            if dp[i] + 1 > dp[i + 1]:
                dp[i + 1] = dp[i] + 1; back[i + 1] = (i, sep)
        # words
        stack = [('', i)]
        while stack:
            pref, j = stack.pop()
            if j >= n: continue
            for c in chars[j]:
                if not c.isalpha(): continue
                w = pref + c
                if w in prefixes:
                    if w in words and len(w) >= 2:
                        sc = dp[i] + 2 * len(w)
                        if sc > dp[i + len(w)]:
                            dp[i + len(w)] = sc
                            back[i + len(w)] = (i, w)
                    if len(w) < 24:
                        stack.append((w, j + 1))
    if dp[n] < 0: return (-1, None)
    out = []
    k = n
    while k > 0:
        i, tok = back[k]
        out.append(tok); k = i
    out.reverse()
    return (dp[n] / (2.0 * n), ''.join(out))

def stone(r, c):
    return D[72 + 24 * r:72 + 24 * r + 24, 56 + 24 * c:56 + 24 * c + 24]

def readings(t):
    obs_at = {}
    for (x, y), v in CORNERS:
        pass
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
    allout = {}
    for r in range(10):
        for c in range(10):
            t = stone(r, c)
            if not t.any(): continue
            recs = []
            for nm, pi, dmg, inv in readings(t):
                tr = untr(t, nm, inv)
                core = core_rm(tr)
                rec = core[10:64]
                cs = [byte_cands(x, pi, inv) for x in rec]
                sc, tx = word_dp(cs)
                seams = [seam_of(tr, e) for e in (EDGE_N, EDGE_E, EDGE_S, EDGE_W)]
                recs.append(dict(nm=nm, pi=list(pi), dmg=dmg, sc=round(sc, 3), tx=tx,
                                 seams=seams, serial=int.from_bytes(core[0:2], 'big'),
                                 costs=[int.from_bytes(core[2+2*i:4+2*i], 'big') for i in range(4)]))
            recs.sort(key=lambda d: -d['sc'])
            allout[f'{r},{c}'] = recs
    json.dump(allout, open(f'{SCR}/decoded_all.json', 'w'))
    for k, recs in allout.items():
        b0 = recs[0]
        print(f'{k} n={len(recs):3d} sc={b0["sc"]:5.2f} {b0["nm"]:4s} pi={b0["pi"]} dmg={b0["dmg"]} serial={b0["serial"]:5d} seams={b0["seams"]}')
        print('     ', repr(b0['tx']))
