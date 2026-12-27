import numpy as np, json, collections
from itertools import permutations
nR=np.load('nR.npy')%4; A=np.load('A_aligned.npy')%4; D=((A-nR)%4)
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
def core_rm(tr):
    out=bytearray()
    for y in range(4,20):
        for x in range(4,20,4):
            v=[int(tr[y,x+i]) for i in range(4)]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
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
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
def pr(b): return sum(32<=x<127 for x in b)
rows={}
for r in range(10):
    for c in range(10):
        t=tile(D,r,c)
        best=[]
        for nm,pi,dmg,inv in readings(t):
            tr=untr(t,nm,inv)
            core=core_rm(tr)
            rec=core[10:64]
            best.append((pr(rec),dmg,nm,pi,core))
        best.sort(key=lambda x:(-x[0],x[1]))
        rows[f'{r},{c}']=best
json.dump({k:[(p,d,nm,list(pi),core.hex()) for p,d,nm,pi,core in v] for k,v in rows.items()}, open('receipt_scan.json','w'))
dist=collections.Counter(v[0][0] for v in rows.values())
print('best-receipt printability dist:', dict(sorted(dist.items())))
for k,v in rows.items():
    p,d,nm,pi,core=v[0]
    if p>=50:
        print(k, 'pr',p,'dmg',d,'nm',nm,'pi',pi)
        print('   ', repr(core[10:64]))
