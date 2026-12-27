from PIL import Image
import numpy as np

im = np.array(Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('RGB')).astype(int)
pal = np.array([
 (180,202,172),(189,199,220),(218,175,155),(158,190,200),
 (171,165,190),(155,188,167),(218,201,160)],dtype=int)
INK=np.array((22,35,40)); WHITE=np.array((251,248,235)); BG=np.array((237,230,206))

def nearest(px, arr):
    d = np.abs(arr - px).sum(axis=1)
    i = int(d.argmin()); return i, int(d[i])

def cell_color_corner(x0,y0):
    # use bottom-left 2x2 pixels of the cell
    blk = im[y0+8:y0+10, x0:x0+2].reshape(-1,3)
    # find the most common nearest palette color
    votes=[]
    for px in blk:
        i,d = nearest(px, pal)
        if d<=15: votes.append(i)
    if votes:
        vals,counts = np.unique(votes, return_counts=True)
        return int(vals[counts.argmax()])
    return -1

AX,AY,ACS,N = 35,90,10,96
atlas = np.zeros((N,N),dtype=int)
for r in range(N):
    for c in range(N):
        atlas[r,c] = cell_color_corner(AX+c*ACS, AY+r*ACS)
u,cnt = np.unique(atlas,return_counts=True)
print("atlas colors:", dict(zip(u.tolist(),cnt.tolist())))

plates = [[1020,112,25,11],[1308,112,25,11],[1596,112,25,11],[1020,438,25,11],[1308,438,25,11],[1596,438,25,11]]
P=[]
for k,(x0,y0,w,h) in enumerate(plates):
    g=np.zeros((h,w),dtype=int)
    for r in range(h):
        for c in range(w):
            g[r,c]=cell_color_corner(x0+c*10,y0+r*10)
    P.append(g)
    u,cn=np.unique(g,return_counts=True)
    print("plate",k, dict(zip(u.tolist(),cn.tolist())), "bad:", int((g<0).sum()))
np.save('atlas_colors.npy',atlas)
np.save('plate_colors.npy',np.array(P))

# match plates (and 8 orientations) to atlas
def dihedral(a):
    out=[]
    for k in range(4):
        r=np.rot90(a,k); out.append(r); out.append(np.fliplr(r))
    return out

for k,g in enumerate(P):
    H,W=g.shape
    best=[]
    for oi,pat in enumerate(dihedral(g)):
        for r in range(N-H+1):
            for c in range(N-W+1):
                sub=atlas[r:r+H,c:c+W]
                mm=int((sub!=pat).sum())
                if mm==0:
                    best.append((r,c,oi,mm))
    print("plate",k,"exact matches:",len(best), best[:10])
