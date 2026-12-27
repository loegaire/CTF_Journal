#!/usr/bin/env python3
"""Pick best text reading per tile via word-DP; print seams."""
import json, sys

SCR = '/home/thinh/ctf/bypassctf/scratch/64'
t = json.load(open(f'{SCR}/seams_table.json'))

words = set()
for line in open('/usr/share/dict/linux.words'):
    w = line.strip().lower()
    if w.isalpha() and len(w) >= 2: words.add(w)
prefixes = set()
for w in words:
    for i in range(1, len(w) + 1): prefixes.add(w[:i])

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

def word_dp(chars):
    n = len(chars)
    dp = [-10**9] * (n + 1); dp[0] = 0
    back = [None] * (n + 1)
    for i in range(n):
        if dp[i] < 0: continue
        if any(not c.isalpha() for c in chars[i]):
            if dp[i] + 1 > dp[i + 1]:
                dp[i + 1] = dp[i] + 1; back[i + 1] = (i, sorted(c for c in chars[i] if not c.isalpha())[0])
        stack = [('', i)]
        while stack:
            pref, j = stack.pop()
            if j >= n: continue
            for c in chars[j]:
                if not c.isalpha(): continue
                w = pref + c
                if w in prefixes:
                    if w in words:
                        sc = dp[i] + 2 * len(w)
                        if sc > dp[i + len(w)]:
                            dp[i + len(w)] = sc; back[i + len(w)] = (i, w)
                    if len(w) < 24: stack.append((w, j + 1))
    if dp[n] < 0: return (-1, None)
    out = []; k = n
    while k > 0:
        i, tok = back[k]; out.append(tok); k = i
    out.reverse()
    return (dp[n] / (2.0 * n), ''.join(out))

def score_reading(u):
    rec = bytes.fromhex(u['rec'])
    chars = [set(chr(y) for y in cands_for(x, u['pi']) if 32 <= y < 127) for x in rec]
    sc, tx = word_dp(chars)
    return sc, tx

if __name__ == '__main__':
    out = {}
    for k, v in t.items():
        rows = []
        seen = set()
        for u in v['all']:
            key = (u['nm'], tuple(u['pi']))
            if key in seen: continue
            seen.add(key)
            sc, tx = score_reading(u)
            rows.append((sc, u['nm'], u['pi'], u['dmg'], u['seams'], u['serial'], u['costs'], tx))
        rows.sort(key=lambda r: -r[0])
        out[k] = rows
    json.dump(out, open(f'{SCR}/best_reading.json', 'w'))
    for k in sorted(out, key=lambda k: -out[k][0][0]):
        r = out[k][0]
        print(f'{k:4s} sc={r[0]:.2f} {r[1]:4s} pi={r[2]} dmg={r[3]} seams={r[4]} serial={r[5]}')
        print('     ', r[7])
