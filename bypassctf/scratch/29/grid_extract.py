from PIL import Image
import numpy as np
from collections import Counter

IMG='/home/thinh/ctf/bypassctf/scratch/29/../jackson_plain.png'
IMG='/home/thinh/ctf/bypassctf/scratch/jackson_plain.png'
im = np.array(Image.open(IMG).convert('RGB')).astype(int)
H,W,_ = im.shape
pal = np.array([
 (180,202,172),(189,199,220),(218,175,155),(158,190,200),
 (171,165,190),(155,188,167),(218,201,160)],dtype=int)
BG = np.array((237,230,206)); INK=np.array((22,35,40)); WHITE=np.array((251,248,235))

def classify(px):
    d = np.abs(pal - px).sum(axis=1)
    i = int(d.argmin())
    if d[i] <= 12: return i
    if np.abs(BG-px).sum() <= 12: return -1
    if np.abs(INK-px).sum() <= 20: return -2
    if np.abs(WHITE-px).sum() <= 12: return -3
    return -9

def cellcolor(x0,y0,cs=10):
    # sample a 4x4 block in the top-left corner of the cell, away from centered glyph (glyph is dark ink over color)
    blk = im[y0+1:y0+4, x0+1:x0+4].reshape(-1,3)
    return classify(blk.mean(axis=0))

# atlas
AX,AY,ACS,N = 35,90,10,96
atlas = np.zeros((N,N),dtype=int)
for r in range(N):
    for c in range(N):
        atlas[r,c] = cellcolor(AX+c*ACS, AY+r*ACS)
uniq,cnt = np.unique(atlas, return_counts=True)
print("atlas color counts:", dict(zip(uniq.tolist(),cnt.tolist())))

# plates
plates = [[1020,112,25,11],[1308,112,25,11],[1596,112,25,11],[1020,438,25,11],[1308,438,25,11],[1596,438,25,11]]
P = []
for k,(x0,y0,w,h) in enumerate(plates):
    g = np.zeros((h,w),dtype=int)
    for r in range(h):
        for c in range(w):
            g[r,c] = cellcolor(x0+c*10, y0+r*10)
    P.append(g)
    u,cn = np.unique(g, return_counts=True)
    print("plate",k,"colors",dict(zip(u.tolist(),cn.tolist())))
np.save('atlas_colors.npy', atlas)
np.save('plate_colors.npy', np.array(P))
