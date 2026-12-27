from PIL import Image
import numpy as np
im = np.array(Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('RGB')).astype(int)
pal = np.array([(180,202,172),(189,199,220),(218,175,155),(158,190,200),(171,165,190),(155,188,167),(218,201,160)],dtype=int)
def cellcol(px):
    d=np.abs(pal-px).sum(axis=1); i=int(d.argmin())
    return i if d[i]<=20 else -1
# atlas sample: use top-left pixel area (x0+0..1, y0+0..1) of 10px cell
AX,AY,ACS,N = 35,90,10,96
atlas=np.full((N,N),-1,dtype=int)
for r in range(N):
    for c in range(N):
        cx,cy=AX+c*ACS, AY+r*ACS
        blk=im[cy:cy+2, cx:cx+2].reshape(-1,3).mean(axis=0)
        atlas[r,c]=cellcol(blk)
print("atlas bad:", int((atlas<0).sum()), "counts:", dict(zip(*np.unique(atlas,return_counts=True))))
P=np.load('plates11_colors.npy')
print("P shape", P.shape, "bad", int((P<0).sum()))
def dihedral(a):
    out=[]
    for k in range(4):
        r=np.rot90(a,k); out.append((r,f"r{k*90}")); out.append((np.fliplr(r),f"r{k*90}+flip"))
    return out
for k in range(6):
    g=P[k]
    print("plate", "ABCDEF"[k])
    for pat,on in dihedral(g):
        H,W=pat.shape
        for r in range(N-H+1):
            for c in range(N-W+1):
                sub=atlas[r:r+H,c:c+W]
                mm=int((sub!=pat).sum())
                if mm<=6:
                    print("  match", on, "at", (r,c), "mm", mm)
