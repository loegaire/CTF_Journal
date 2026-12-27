import numpy as np
from itertools import permutations
nR=np.load('nR.npy')%4; nB=np.load('nB.npy')%4
M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
NAMES=list(d4.__code__.co_consts[1]) if False else ['id','r90','r180','r270','fh','fv','tp','at']
PERMS=list(permutations(range(4)))
def rot(t,nm):
    tr=np.zeros((24,24),dtype=np.int64)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=t[oy,ox]
    return tr
def best_agreement(ta, tb):
    best=0
    for nm in NAMES:
        rb=rot(tb,nm)
        # contingency: ta value v vs rb value w
        cont=np.zeros((4,4),dtype=np.int64)
        for v in range(4):
            for w in range(4):
                cont[v,w]=np.sum((ta==v)&(rb==w))
        for pi in PERMS:
            sc=int(sum(cont[pi[w],w] for w in range(4)))
            if sc>best: best=sc
    return best/576.0
tiles=[(0,0),(0,1),(1,1),(4,4),(9,9),(5,2)]
# pre-store nR tiles
tR={k:nR[72+24*k[0]:72+24*k[0]+24, 56+24*k[1]:56+24*k[1]+24].astype(np.int64) for k in tiles}
res=[]
for dy in range(-23,24):
    for dx in range(-23,24):
        tot=0; n=0
        for k in tiles:
            r,c=k; y0=72+24*r+dy; x0=56+24*c+dx
            if y0<0 or x0<0 or y0+24>353 or x0+24>353: continue
            win=nB[y0:y0+24, x0:x0+24].astype(np.int64)
            tot+=best_agreement(tR[k],win); n+=1
        if n==len(tiles): res.append((tot/n,dy,dx))
res.sort(reverse=True)
print('top shifts (avg best agreement over tiles):')
for x in res[:10]: print('  ',x)
