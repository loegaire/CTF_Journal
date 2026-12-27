import numpy as np, random
from itertools import permutations
nR=np.load('nR.npy')%4; nB=np.load('nB.npy')%4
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
    return min(bin(w^cw).count('1') for cw in CODES.values())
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
                yield nm,pi,dmg,inv
def valid_full(t):
    # any reading with seams all near<=2
    out=[]
    for nm,pi,dmg,inv in readings(t):
        tr=untr(t,nm,inv)
        sds=[]
        ok=True
        for e in 'NESW':
            w=sum((1 if int(tr[y,x])==1 else 0)<<i for i,(x,y) in enumerate(EDGES[e]))
            d=near(w)
            if d>2: ok=False; break
            sds.append(d)
        if ok: out.append((nm,pi,dmg,sds))
    return out
# null
random.seed(1)
c=0
for _ in range(2000):
    t=np.random.randint(0,4,(24,24))
    if valid_full(t): c+=1
print('null valid_full prob', c/2000)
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
            v=valid_full(Dt)
            if v: hits.append((nm,pi,len(v),v[0][2],v[0][3]))
    print((r,c),'full-valid hits:',len(hits), hits[:6])
