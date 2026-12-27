from PIL import Image
import numpy as np
from collections import Counter
im = np.array(Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('RGB')).astype(int)
pal = np.array([(180,202,172),(189,199,220),(218,175,155),(158,190,200),(171,165,190),(155,188,167),(218,201,160)],dtype=int)
AX,AY,ACS,N=35,90,10,96
atlas=np.full((N,N),-1,dtype=int)
for r in range(N):
    for c in range(N):
        blk=im[AY+r*ACS:AY+r*ACS+ACS, AX+c*ACS:AX+c*ACS+ACS].reshape(-1,3)
        d=np.abs(blk[:,None,:]-pal[None,:,:]).sum(axis=2)
        near=d.argmin(axis=1); dist=d.min(axis=1)
        ok=near[dist<=20]
        if len(ok):
            vals,cnts=np.unique(ok,return_counts=True)
            atlas[r,c]=int(vals[cnts.argmax()])
        else: atlas[r,c]=-1
print("atlas bad:",int((atlas<0).sum()), dict(zip(*np.unique(atlas,return_counts=True))))
np.save('atlas_colors_robust.npy', atlas)

P=np.load('plates11_colors.npy')
# also robust plate colors
PL = {'A':(1020,112),'B':(1308,112),'C':(1596,112),'D':(1020,438),'E':(1308,438),'F':(1596,438)}
P2=np.full((6,11,11),-1,dtype=int)
for k,(x0,y0) in enumerate(PL.values()):
    for r in range(11):
        for c in range(11):
            blk=im[y0+r*25:y0+r*25+25, x0+c*25:x0+c*25+25].reshape(-1,3)
            d=np.abs(blk[:,None,:]-pal[None,:,:]).sum(axis=2)
            near=d.argmin(axis=1); dist=d.min(axis=1)
            ok=near[dist<=20]
            vals,cnts=np.unique(ok,return_counts=True)
            P2[k,r,c]=int(vals[cnts.argmax()])
np.save('plates11_colors_robust.npy',P2)
print("plate bad:",int((P2<0).sum()))

def dihedral(a):
    out=[]
    for k in range(4):
        r=np.rot90(a,k); out.append((r,f"r{k*90}")); out.append((np.fliplr(r),f"r{k*90}+flip"))
    return out
for k in range(6):
    g=P2[k]
    res=[]
    for pat,on in dihedral(g):
        H,W=pat.shape
        for r in range(N-H+1):
            for c in range(N-W+1):
                sub=atlas[r:r+H,c:c+W]
                mm=int((sub!=pat).sum())
                if mm<=10:
                    res.append((mm,on,r,c))
    res.sort()
    print("plate","ABCDEF"[k], res[:8])
