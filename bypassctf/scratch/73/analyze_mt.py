#!/usr/bin/env python3
"""Test whether collected response IVs are consecutive Python MT19937 outputs.

Each 12-byte IV could be 3 consecutive 32-bit outputs from random.randbytes(12)
(= getrandbits(96).to_bytes(12,'little')). We try 4 word-order interpretations
and every alignment in the flattened word stream: for a window of 624 words,
untemper to recover state S, twist S, and check whether temper(twist(S)[0])
equals the next observed word.
"""
import json, base64, sys

MASK = 0xffffffff
N = 624
M = 397

def untemper(y):
    y &= MASK
    y ^= y >> 18
    y ^= (y << 15) & 0xefc60000
    # invert y ^= (y << 7) & 0x9d2c5680 (left shift)
    x = y
    for _ in range(6):
        x = y ^ ((x << 7) & 0x9d2c5680)
    y = x & MASK
    # invert y ^= y >> 11
    x = y
    for _ in range(6):
        x = y ^ (x >> 11)
    return x & MASK

def temper(y):
    y &= MASK
    y ^= y >> 11
    y ^= (y << 7) & 0x9d2c5680
    y ^= (y << 15) & 0xefc60000
    y ^= y >> 18
    return y & MASK

def twist(st):
    new = [0]*N
    for i in range(N):
        y = (st[i] & 0x80000000) | (st[(i+1) % N] & 0x7fffffff)
        v = st[(i+M) % N] ^ (y >> 1)
        if y & 1:
            v ^= 0x9908b0df
        new[i] = v & MASK
    return new

def le32(b): return int.from_bytes(b, 'little')
def be32(b): return int.from_bytes(b, 'big')

def words_for(recs, mode):
    out = []
    for r in recs:
        b = base64.b64decode(r['iv'])
        if len(b) != 12:
            raise SystemExit(f"unexpected iv len {len(b)}")
        if mode == 'LE_forward':
            out += [le32(b[0:4]), le32(b[4:8]), le32(b[8:12])]
        elif mode == 'BE_forward':
            out += [be32(b[0:4]), be32(b[4:8]), be32(b[8:12])]
        elif mode == 'LE_reverse':
            out += [le32(b[8:12]), le32(b[4:8]), le32(b[0:4])]
        elif mode == 'BE_reverse':
            out += [be32(b[8:12]), be32(b[4:8]), be32(b[0:4])]
    return out

def scan(words, limit=None):
    """Return list of (alignment, position) where window predicts next word."""
    hits = []
    nw = len(words)
    if nw < N + 1:
        return hits
    for s in range(0, nw - N):
        st = [untemper(w) for w in words[s:s+N]]
        nxt = twist(st)[0]
        pred = temper(nxt)
        if pred == words[s+N]:
            hits.append(s)
    return hits

def main(path):
    d = json.load(open(path))
    recs = d['ivs']
    print(f"records: {len(recs)}  (words per mode: {len(recs)*3})")
    allhits = {}
    for mode in ['LE_forward', 'BE_forward', 'LE_reverse', 'BE_reverse']:
        words = words_for(recs, mode)
        hits = scan(words)
        print(f"mode {mode}: hits={hits[:10]}")
        allhits[mode] = hits
    if not any(allhits.values()):
        print("NO MT19937 alignment found (IVs likely not consecutive MT outputs)")
    else:
        print("MT19937 CONFIRMED:", allhits)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/home/thinh/ctf/bypassctf/scratch/73/ivs.json')
