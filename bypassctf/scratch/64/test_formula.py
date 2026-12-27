import numpy as np
from itertools import permutations
nR=np.load('nR.npy')%4; nB=np.load('nB.npy')%4
NAMES=['id','r90','r180','r270','fh','fv','tp','at']; M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
CORNERS=[((1,1),3),((22,1),2),((22,22),1),((1,22),0)]
def untr(t,nm,inv):
    tr=np.zeros((24,24),dtype=int)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=inv[int(t[oy,ox])]
    return tr
def corner_ok(t):
    # is there nm,pi with <=2 damage?
    cnt=0
    for nm in NAMES:
        obs={}
        for (x,y),v in CORNERS:
            ox,oy=d4(nm,x,y); obs[v]=int(t[oy,ox])
        for pi in permutations(range(4)):
            dmg=0; good=True
            for v in range(4):
                o=obs[v]; pv=pi[v]
                if o==pv: continue
                if o==(pv^2): dmg+=1; continue
                good=False; break
            if good and dmg<=2: cnt+=1
    return cnt
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
for (r,c) in [(0,0),(0,4),(2,0),(9,9)]:
    tR=tile(nR,r,c); tB=tile(nB,r,c)
    hits=[]
    for nm in NAMES:
        for pi in permutations(range(4)):
            inv=[0]*4
            for v,pv in enumerate(pi): inv[pv]=v
            tb=untr(tB,nm,inv)
            Dt=(tb-tR)%4
            n=corner_ok(Dt)
            if n>0: hits.append((nm,pi,n))
    print((r,c),'transform hits:',len(hits), hits[:6])
