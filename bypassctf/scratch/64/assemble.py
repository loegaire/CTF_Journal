import numpy as np, json
from itertools import permutations
from collections import Counter, defaultdict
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
    return min((bin(w^cw).count('1'),c) for c,cw in CODES.items())
CORNERS=[((1,1),3),((22,1),2),((22,22),1),((1,22),0)]
def untr(t,nm,inv):
    tr=np.zeros((24,24),dtype=int)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=inv[int(t[oy,ox])]
    return tr
def readings(t):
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
            if good and dmg<=2:
                inv=[0]*4
                for v,pv in enumerate(pi): inv[pv]=v
                yield nm,tuple(pi),dmg,inv
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
opts={}
for r in range(10):
    for c in range(10):
        t=tile(D,r,c); rows=[]
        for nm,pi,dmg,inv in readings(t):
            tr=untr(t,nm,inv); seams=[]; sds=[]; ok=True
            for e in 'NESW':
                w=sum((1 if int(tr[y,x])==1 else 0)<<i for i,(x,y) in enumerate(EDGES[e]))
                d,val=near(w); sds.append(d)
                if d>2: ok=False
                seams.append(val)
            rows.append(dict(nm=nm,pi=pi,dmg=dmg,seams=tuple(seams),sds=tuple(sds),ok=ok))
        opts[f'{r},{c}']=rows
json.dump({k:[{**u,'pi':list(u['pi']),'seams':list(u['seams']),'sds':list(u['sds'])} for u in v] for k,v in opts.items()}, open('opts_all.json','w'))
# stats
okcount=Counter()
for k,rows in opts.items():
    ok=[u for u in rows if u['ok']]
    okcount[len(ok)]+=1
print('per-stone count of seam-valid readings (all edges<=2):', dict(sorted(okcount.items())))
# how many unique seam tuples among seam-valid
uniqdist=Counter()
for k,rows in opts.items():
    uniq=set(u['seams'] for u in rows if u['ok'])
    uniqdist[len(uniq)]+=1
print('distinct seam tuples per stone (seam-valid):', dict(sorted(uniqdist.items())))
