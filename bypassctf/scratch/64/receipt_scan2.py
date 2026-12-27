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
def core_row(tr):
    out=bytearray()
    for y in range(4,20):
        for x in range(4,20,4):
            v=[int(tr[y,x+i]) for i in range(4)]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
def core_quad2x2(tr):
    out=bytearray()
    for y in range(4,20,2):
        for x in range(4,20,2):
            v=[int(tr[y,x]),int(tr[y,x+1]),int(tr[y+1,x]),int(tr[y+1,x+1])]
            out.append((v[0]<<6)|(v[1]<<4)|(v[2]<<2)|v[3])
    return bytes(out)
def core_quad2x2b(tr):
    # variant: TL,BL,TR,BR? or column-major
    out=bytearray()
    for y in range(4,20,2):
        for x in range(4,20,2):
            v=[int(tr[y,x]),int(tr[y+1,x]),int(tr[y,x+1]),int(tr[y+1,x+1])]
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
layouts={'row4':core_row,'quad2x2':core_quad2x2,'quad2x2b':core_quad2x2b}
for lname,fn in layouts.items():
    dist=collections.Counter(); lenok=0; examples=[]
    for r in range(10):
        for c in range(10):
            t=tile(D,r,c)
            best=None
            for nm,pi,dmg,inv in readings(t):
                core=fn(untr(t,nm,inv)); rec=core[10:64]
                key=(pr(rec),-dmg)
                if best is None or key>best[0]: best=(key,nm,pi,dmg,core)
            key,nm,pi,dmg,core=best
            dist[key[0]]+=1
            rec=core[10:64]; L=(rec[0]<<8)|rec[1]
            if 1<=L<=52: lenok+=1; examples.append((f'{r},{c}',nm,pi,dmg,L,rec[:16]))
    print('layout',lname,'printability dist',dict(sorted(dist.items())))
    print('   stones with L=rec[0:2] in 1..52:',lenok, examples[:5])
