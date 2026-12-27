import numpy as np, hashlib
from itertools import permutations
nR=np.load('nR.npy')%4; nB=np.load('nB.npy')%4; A=np.load('A_aligned.npy')%4; D=(A-nR)%4
NAMES=['id','r90','r180','r270','fh','fv','tp','at']; M=23
def d4(nm,x,y):
    return {'id':(x,y),'r90':(M-y,x),'r180':(M-x,M-y),'r270':(y,M-x),'fh':(M-x,y),'fv':(x,M-y),'tp':(y,x),'at':(M-y,M-x)}[nm]
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]
def untr(t,nm,inv):
    tr=np.zeros((24,24),dtype=np.uint8)
    for y in range(24):
        for x in range(24):
            ox,oy=d4(nm,x,y); tr[y,x]=inv[int(t[oy,ox])]
    return tr
def all_transforms(t):
    out={}
    for nm in NAMES:
        rot=np.zeros((24,24),dtype=np.uint8)
        for y in range(24):
            for x in range(24):
                ox,oy=d4(nm,x,y); rot[y,x]=t[oy,ox]
        for pi in permutations(range(4)):
            inv=[0]*4
            for v,pv in enumerate(pi): inv[pv]=v
            tr=np.take(inv,rot)
            h=hashlib.md5(tr.tobytes()).digest()
            out[h]=(nm,pi,tr)
    return out
def H(arr): return hashlib.md5(np.ascontiguousarray(arr,dtype=np.uint8).tobytes()).digest()
for (r,c) in [(0,0),(0,4),(4,4),(9,9),(2,0)]:
    d=tile(D,r,c); trR=all_transforms(tile(nR,r,c)); trB=all_transforms(tile(nB,r,c))
    found=[]
    for h,(nmA,piA,ta) in trR.items():
        for opname,X in [('TA+TB', (d - ta)%4), ('TB-TA', (ta + d)%4), ('TA-TB', (ta - d)%4), ('TA^TB', d ^ ta)]:
            hx=H(X)
            if hx in trB:
                nmB,piB,_=trB[hx]
                found.append((opname,nmA,piA,nmB,piB))
    print((r,c),'combo hits:',found[:5], 'count',len(found))
