import numpy as np
from PIL import Image

im = np.array(Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('RGB')).astype(int)
pal = np.array([(180,202,172),(189,199,220),(218,175,155),(158,190,200),(171,165,190),(155,188,167),(218,201,160)],dtype=int)
def cellcol(px):
    d=np.abs(pal-px).sum(axis=1); i=int(d.argmin()); return i if d[i]<=20 else -1
AX,AY,ACS,N=35,90,10,96
atlas=np.zeros((N,N),dtype=int)
for r in range(N):
    for c in range(N):
        atlas[r,c]=cellcol(im[AY+r*ACS:AY+r*ACS+2, AX+c*ACS:AX+c*ACS+2].reshape(-1,3).mean(axis=0))
P=np.load('plates11_colors.npy')

def dihedral(a):
    out=[]
    for k in range(4):
        r=np.rot90(a,k); out.append((r,f"r{k*90}")); out.append((np.fliplr(r),f"r{k*90}+flip"))
    return out

# candidate anchor points (i,j) with position (2+14i, 2+14j)
cands={}
for k in range(6):
    g=P[k]
    cs=[]
    for pat,on in dihedral(g):
        H,W=pat.shape
        for r in range(N-H+1):
            for c in range(N-W+1):
                sub=atlas[r:r+H,c:c+W]
                d=(sub!=pat)
                mm=int(d.sum())
                if mm<=6:
                    ys,xs=np.where(d)
                    cs.append((r,c,on,mm,list(zip(ys.tolist(),xs.tolist()))))
    cands[k]=cs
    print("plate", "ABCDEF"[k])
    for r,c,on,mm,mis in cs:
        print(f"   pos=({r},{c}) orient={on} mm={mm} mismatches(plate rc)={mis}  anchor_idx=({(r-2)/14:.0f},{(c-2)/14:.0f})" if (r-2)%14==0 and (c-2)%14==0 else f"   pos=({r},{c}) mm={mm} NONLATTICE")

# range2 reconstruction
pts={'A':(0,0),'B':(1,0),'C':(2,5),'D':(2,2),'E':(0,2),'F':(-3,1)}
names='ABCDEF'
print("\n--- Range2 check (squared distances) ---")
vals={('A','B'):196,('A','C'):5684,('A','D'):1568,('A','F'):1960,('B','C'):5096,('B','D'):980,('B','E'):980,('B','F'):3332,('C','D'):1764,('C','E'):2548,('C','F'):8036,('D','E'):784,('D','F'):5096,('E','F'):1960}
for (a,b),v in vals.items():
    dx=pts[a][0]-pts[b][0]; dy=pts[a][1]-pts[b][1]
    print(a+b, v, "pred", 196*(dx*dx+dy*dy), "OK" if 196*(dx*dx+dy*dy)==v else "MISMATCH")

# enumerate D4+translations that fit in 0..5
import itertools
def transforms(p):
    out=[]
    for fx in (1,-1):
        for fy in (1,-1):
            for swap in (0,1):
                for tx in range(-10,11):
                    for ty in range(-10,11):
                        q={}
                        for k,(x,y) in pts.items():
                            a,b = fx*x, fy*y
                            if swap: a,b = b,a
                            q[k]=(a+tx, b+ty)
                        if all(0<=v<=5 for xy in q.values() for v in xy):
                            out.append((fx,fy,swap,tx,ty,q))
    return out
tr = transforms(pts)
print("fitting transforms:", len(tr))
# candidate index sets per plate (from color matches): (row,col) = (y,x)
cand_idx={k:set(((r-2)//14,(c-2)//14) for r,c,on,mm,mis in cands[k]) for k in range(6)}
for i in range(6): print("cand", names[i], sorted(cand_idx[i]))
matches=0
for fx,fy,swap,tx,ty,q in tr:
    ok=True
    for i,k in enumerate(names):
        x,y=q[k]
        if (y,x) not in cand_idx[i]:
            ok=False; break
    if ok:
        matches+=1
        print("FULL MATCH", fx,fy,swap,tx,ty, q)
print("full matches:", matches)
