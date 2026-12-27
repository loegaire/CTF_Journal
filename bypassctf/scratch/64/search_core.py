import numpy as np
from scipy.signal import fftconvolve
from itertools import permutations
nR=np.load('nR.npy')%4; nB=np.load('nB.npy')%4; A=np.load('A_aligned.npy')%4
def tile(X,r,c): return X[72+24*r:72+24*r+24, 56+24*c:56+24*c+24]

def search(img, target, perms):
    # target: 16x16 core values 0..3; img: 353x353
    H,W=img.shape; h,w=target.shape
    C=np.zeros((4,4,H-h+1,W-w+1),dtype=np.float32)
    for a in range(4):
        ta=(target==a).astype(np.float32)
        for b in range(4):
            ib=(img==b).astype(np.float32)
            C[a,b]=fftconvolve(ib, ta[::-1,::-1], mode='valid')
    # best perm score per offset
    best=np.full((H-h+1,W-w+1), -1, dtype=np.float32)
    bestperm=np.zeros((H-h+1,W-w+1), dtype=np.int8)
    for i,p in enumerate(perms):
        s=sum(C[a,p[a]] for a in range(4))
        m=s>best
        best[m]=s[m]; bestperm[m]=i
    idx=np.unravel_index(np.argsort(best.ravel())[::-1][:8], best.shape)
    return [(float(best[y,x]), int(bestperm[y,x]), int(y), int(x)) for y,x in zip(*idx)]

PERMS=list(permutations(range(4)))
for (r,c) in [(0,0),(0,4),(4,4)]:
    target=tile(A,r,c)[4:20,4:20]
    for nm,img in [('nR',nR),('nB',nB)]:
        res=search(img,target,PERMS)
        print((r,c),nm,'top matches (score,perm,y,x):',res[:4], ' (16x16=256)')
