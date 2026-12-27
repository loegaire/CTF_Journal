import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json
from chainlib import parse_record
plain=open('chunk8_plain.bin','rb').read()
title,arts=parse_record(8,plain)
obs=arts[0]['obs'][0]['json']
C=obs['costs']; prec=[tuple(p) for p in obs['precedence']]
N=len(C); print("N",N,"prec",prec)
pred=[0]*N
for a,b in prec: pred[b]|=(1<<a)
START=0; END=N-1
INF=10**9
from functools import lru_cache
import sys
sys.setrecursionlimit(10000)
# dp(mask,last): min cost to complete from last to END visiting all not in mask
from functools import lru_cache
@lru_cache(maxsize=None)
def dp(mask,last):
    if mask == (1<<N)-1:
        return 0 if last==END else INF
    if last==END: return INF
    best=INF
    for v in range(N):
        if mask>>v & 1: continue
        if (pred[v] & ~mask)!=0: continue  # predecessors not all visited
        c=C[last][v]
        if c is None: continue
        r=dp(mask|(1<<v), v)
        if r<INF and c+r<best: best=c+r
    return best
full=(1<<N)-1
import time
t0=time.time()
opt=dp(1<<START, START)
print("opt",opt,"time %.1fs"%(time.time()-t0))
# check precedence involving END: END must be last, so any precedence (a,END) fine; (END,b) impossible
# reconstruct lex smallest
mask=1<<START; last=START; seq=[START]; rem=opt
while mask!=full:
    for v in range(N):
        if mask>>v&1: continue
        if (pred[v]&~mask): continue
        c=C[last][v]
        if c is None: continue
        r=dp(mask|(1<<v), v)
        if r<INF and c+r==rem:
            seq.append(v); rem-=c; mask|=1<<v; last=v; break
    else:
        print("reconstruct fail"); break
print("seq",seq)
print("check end", seq[-1]==END, "len", len(seq), "cost", opt)
ans=f"{opt}|"+",".join(map(str,seq))
print("ANSWER:",ans)
open('p14_itinerary_ans.txt','w').write(ans)
