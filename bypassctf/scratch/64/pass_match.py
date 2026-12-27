import numpy as np
from itertools import permutations
nR=np.load('nR.npy')%4; nB=np.load('nB.npy')%4
NAMES=['id','r90','r180','r270','fh','fv','tp','at']; M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24].astype(int)
def rot(t,nm):
    tr=np.zeros((24,24),dtype=int)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=t[oy,ox]
    return tr
PERMS=list(permutations(range(4)))
# precompute best permutation agreement between two tiles A (source) and B, allowing transform of B
def best_match(ta, tb):
    best=(0,None,None)
    # align: ta should equal pi(rot(tb,nm)) -> for each nm, contingency, then best pi
    for nm in NAMES:
        rb=rot(tb,nm)
        cont=np.zeros((4,4),dtype=int)
        for v in range(4):
            sm=ta==v
            for w in range(4):
                cont[v,w]=np.sum(sm & (rb==w))
        # best value perm: pi maps canonical/observed w -> v; maximize sum_w cont[pi[w], w]
        for pi in PERMS:
            sc=sum(cont[pi[w],w] for w in range(4))
            if sc>best[0]: best=(sc,nm,pi)
    return best[0]/576.0, best[1], best[2]
ta=tile(nR,0,0)
res=[]
for r in range(10):
    for c in range(10):
        tb=tile(nB,r,c)
        res.append((best_match(ta,tb), r,c))
res.sort(reverse=True)
print('nR(0,0) vs all nB tiles:')
for x in res[:5]: print('  ',x)
ta=tile(nR,4,4)
res=[]
for r in range(10):
    for c in range(10):
        tb=tile(nB,r,c)
        res.append((best_match(ta,tb), r,c))
res.sort(reverse=True)
print('nR(4,4) vs all nB tiles:')
for x in res[:5]: print('  ',x)
