import json
d = open('/home/thinh/ctf/bypassctf/artifacts/winter_protocol.txt').read()
j = json.loads(d[:d.index("\n")])
L = j["layers"]; G = j["glyphs"]; B = j["budget"]
NL = len(L)
print("layers", NL, "budget", B)

# DP over layers: f(i, node, rem_budget) = max reward from layer i..NL-1
from functools import lru_cache
import sys
sys.setrecursionlimit(100000)

# edges per layer: dict (prior,dest)->(cost,reward)
E = []
for lay in L:
    e = {}
    for p, q, c, r in lay:
        e[(p, q)] = (c, r)
    E.append(e)

import math
NEG = -10**15
from functools import lru_cache
@lru_cache(maxsize=None)
def f(i, node, rem):
    if i == NL:
        return 0
    best = NEG
    for q in range(4):
        if (node, q) in E[i]:
            c, r = E[i][(node, q)]
            if c <= rem:
                v = r + f(i + 1, q, rem - c)
                if v > best:
                    best = v
    return best

opt = f(0, 0, B)
print("optimal reward:", opt)
# reconstruct lex smallest node seq
node = 0; rem = B
seq = []
for i in range(NL):
    for q in range(4):
        if (node, q) in E[i]:
            c, r = E[i][(node, q)]
            if c <= rem and f(i + 1, q, rem - c) + r == f(i, node, rem):
                seq.append(q); rem -= c; node = q
                break
    else:
        print("STUCK at", i); break
print("seq len", len(seq), "rem budget", rem, "spent", B - rem)
dis = "".join(G[i][seq[i]] for i in range(NL))
print("DISPATCH:", dis)
open('/home/thinh/ctf/bypassctf/scratch/ch27_dispatch.txt', 'w').write(dis)
# total cost/reward check
tot = 0; node = 0; ctot = 0
for i in range(NL):
    c, r = E[i][(node, seq[i])]
    ctot += c; tot += r; node = seq[i]
print("cost", ctot, "reward", tot)
