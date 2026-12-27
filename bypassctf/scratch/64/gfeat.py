import numpy as np
from PIL import Image
from collections import Counter
import math
a=np.array(Image.open('/home/thinh/ctf/bypassctf/artifacts/extracted/64/The_Brick_Tax.png').convert('RGB')).astype(int)
G=a[:,:,1]
A=np.load('A_aligned.npy')%4
# core cell indices
ys=[]; xs=[]
for r in range(10):
    for c in range(10):
        for y in range(4,20):
            for x in range(4,20):
                ys.append(72+24*r+y); xs.append(56+24*c+x)
ys=np.array(ys); xs=np.array(xs)
Ay=A[ys,xs]
# gather 6x6 blocks for core cells (25600 blocks)
blocks=G[6*ys[:,None,None]+np.arange(6)[None,:,None], 6*xs[:,None,None]+np.arange(6)[None,None,:]]  # (N,6,6)
B=blocks.reshape(len(ys),36)
print('blocks',B.shape)
def mi(X,Y):
    n=len(X); cx=Counter(X.tolist()); cy=Counter(Y.tolist()); cxy=Counter(zip(X.tolist(),Y.tolist()))
    return sum(c/n*math.log2((c/n)/((cx[p]/n)*(cy[q]/n))) for (p,q),c in cxy.items())
res=[]
for i in range(36):
    for j in range(i+1,36):
        for f,name in [((B[:,i]-B[:,j])%4,'diff4'),((B[:,i]-B[:,j])%2,'diff2'),((B[:,i]+B[:,j])%4,'sum4'),((B[:,i]^B[:,j])&3,'xor2')]:
            m=mi(Ay,f)
            res.append((m,name,i,j))
res.sort(reverse=True)
print('top MI features:')
for x in res[:10]: print('  ',x)
# also single-pixel values mod various
res2=[]
for i in range(36):
    for mod in [2,3,4,5,8]:
        res2.append((mi(Ay,B[:,i]%mod),'mod%d'%mod,i))
res2.sort(reverse=True)
print('top single-pixel MI:',res2[:8])
