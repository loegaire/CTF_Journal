import numpy as np
from itertools import permutations
from collections import Counter
nR=np.load('nR.npy')%4; A=np.load('A_aligned.npy')%4; D=((A-nR)%4)
NAMES=['id','r90','r180','r270','fh','fv','tp','at']; M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
EDGES={'N':[(4+i,0) for i in range(15)],'E':[(23,4+i) for i in range(15)],'S':[(4+i,23) for i in range(15)],'W':[(0,4+i) for i in range(15)]}
DPOS=[2,4,5,6,8,9,10,11,12,13,14]
def enc(data):
    w=0
    for k,p in enumerate(DPOS):
        if (data>>k)&1: w|=1<<p
    for j,p in enumerate((0,1,3,7)):
        par=0
        for i in range(15):
            if i!=p and ((i+1)&(1<<j)): par^=(w>>i)&1
        if par: w|=1<<p
    return w
CB=[0,3,5,6,8,11,13,14,17]
CODES={c:enc(c) for c in CB}
def near(w):
    d,c=min((bin(w^cw).count('1'),c) for c,cw in CODES.items()); return d,c
CORNERS=[((1,1),3),((22,1),2),((22,22),1),((1,22),0)]
def untr(t,nm,inv):
    tr=np.zeros((24,24),dtype=int)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=inv[int(t[oy,ox])]
    return tr
def readings(t,rule):
    for nm in NAMES:
        obs={}
        for (x,y),v in CORNERS:
            ox,oy=d4(nm,x,y); obs[v]=int(t[oy,ox])
        for pi in permutations(range(4)):
            dmg=0; good=True
            for v in range(4):
                o=obs[v]
                if o==pi[v]: continue
                if rule=='obs_xor2' and o==(pi[v]^2): dmg+=1; continue
                if rule=='canon_xor2' and o==pi[v^2]: dmg+=1; continue
                good=False; break
            if good and dmg<=2:
                inv=[0]*4
                for v,pv in enumerate(pi): inv[pv]=v
                yield nm,pi,dmg,inv
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
for rule in ['obs_xor2','canon_xor2']:
    exact=0; valid=0; min_tot=[]; nz_le2=0; seam_opts=[]
    for r in range(10):
        for c in range(10):
            t=tile(D,r,c)
            rows=[]
            for nm,pi,dmg,inv in readings(t,rule):
                tr=untr(t,nm,inv); tot=dmg; seams=[]
                for e in 'NESW':
                    w=sum((1 if int(tr[y,x])==1 else 0)<<i for i,(x,y) in enumerate(EDGES[e]))
                    d,val=near(w); tot+=d; seams.append(val)
                rows.append((tot,dmg,tuple(seams),nm,pi))
            if not rows: continue
            valid+=1
            if any(x[1]==0 for x in rows): exact+=1
            mn=min(x[0] for x in rows); min_tot.append(mn)
            le2=[x for x in rows if x[0]<=2]
            if any(any(v!=0 for v in x[2]) for x in le2): nz_le2+=1
    print(rule,'valid stones',valid,'stones with exact-corner reading',exact, 'min-total dist',dict(sorted(Counter(min_tot).items())), 'stones with nonzero seam in total<=2:',nz_le2)
