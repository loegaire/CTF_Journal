import numpy as np, json
from itertools import permutations
from collections import Counter
nR=np.load('nR.npy')%4; A=np.load('A_aligned.npy')%4; D=((A-nR)%4)
NAMES=['id','r90','r180','r270','fh','fv','tp','at']; M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
EDGES=[(4+i,0) for i in range(15)]+[(23,4+i) for i in range(15)]+[(4+i,23) for i in range(15)]+[(0,4+i) for i in range(15)]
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
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
mins=[]
allsum=[]
for r in range(10):
    for c in range(10):
        t=tile(D,r,c)
        best=(999,None); bestc=(999,None)
        for nm,pi,dmg,inv in readings(t):
            tr=untr(t,nm,inv)
            anom=sum(1 for (x,y) in EDGES if int(tr[y,x]) not in (0,1))
            if anom<best[0]: best=(anom,(nm,pi,dmg))
            if anom+dmg<bestc[0]: bestc=(anom+dmg,(nm,pi,dmg))
        mins.append(best[0]); allsum.append(bestc[0])
        print(f'{r},{c}', 'min_anom',best[0],best[1],' min(anom+dmg)',bestc[0],bestc[1])
print('min_anom dist', dict(sorted(Counter(mins).items())))
print('min(anom+dmg) dist', dict(sorted(Counter(allsum).items())))
