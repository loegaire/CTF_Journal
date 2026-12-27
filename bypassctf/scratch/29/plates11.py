import sys; sys.path.insert(0, '/home/thinh/.local/lib/python3.14/site-packages')
from PIL import Image
import numpy as np
from scipy import ndimage
from rapidocr_onnxruntime import RapidOCR

im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
arr = np.array(im.convert('RGB')).astype(int)
pal = np.array([(180,202,172),(189,199,220),(218,175,155),(158,190,200),(171,165,190),(155,188,167),(218,201,160)],dtype=int)
WHITE=np.array((251,248,235))

PL = {'A':(1020,112),'B':(1308,112),'C':(1596,112),'D':(1020,438),'E':(1308,438),'F':(1596,438)}
CS=25; N=11

def cellcol(px):
    d=np.abs(pal-px).sum(axis=1); i=int(d.argmin())
    return i if d[i]<=20 else -1

# plate colors: sample 3 pixels at top-left corner (x0+1..3, y0+1..3) which is bg unless label near
P={}
for k,(x0,y0) in PL.items():
    g=np.full((N,N),-1,dtype=int)
    for r in range(N):
        for c in range(N):
            cx,cy = x0+c*CS, y0+r*CS
            blk = arr[cy+1:cy+4, cx+1:cx+4].reshape(-1,3)
            col = cellcol(blk.mean(axis=0))
            if col<0:
                blk = arr[cy+CS-4:cy+CS-1, cx+CS-4:cx+CS-1].reshape(-1,3)
                col = cellcol(blk.mean(axis=0))
            g[r,c]=col
    P[k]=g
    u,cnt=np.unique(g,return_counts=True)
    print("plate",k,"colors",dict(zip(u.tolist(),cnt.tolist())),"bad",int((g<0).sum()))
np.save('plates11_colors.npy', np.array([P[k] for k in 'ABCDEF']))

# labels: detect white boxes, assign to plate/cell, OCR
mask = (np.abs(arr-WHITE).sum(axis=2) < 40)
reg = mask[80:750, 1000:1900]
md = ndimage.binary_dilation(reg, iterations=1)
lab,n = ndimage.label(md)
ocr = RapidOCR()
labels={k:{} for k in PL}
for i in range(1,n+1):
    ys,xs = np.where(lab==i)
    if len(ys) < 100: continue
    gx0,gy0,gx1,gy1 = 1000+xs.min(), 80+ys.min(), 1000+xs.max(), 80+ys.max()
    if (gx1-gx0) > 60: continue
    cx,cy=(gx0+gx1)/2,(gy0+gy1)/2
    crop = im.crop((gx0-3,gy0-3,gx1+4,gy1+4))
    big = crop.resize((crop.width*12, crop.height*12), Image.LANCZOS)
    big.save('tmp_num.png')
    res,_ = ocr('tmp_num.png')
    txt = res[0][1] if (res and len(res)>0) else ''
    if txt=='87': txt='07'
    # assign
    best=None
    for k,(x0,y0) in PL.items():
        c=(cx-x0-12.5)/25; r=(cy-y0-12.5)/25
        if -0.6<=c<N-0.4 and -0.6<=r<N-0.4:
            best=(k,int(round(r)),int(round(c)),c,r)
    if best:
        k,r,c,cf,rf = best
        labels[k][(r,c)] = (txt,round(cf,2),round(rf,2))
    else:
        print("UNASSIGNED", gx0,gy0,cx,cy,txt)
for k in 'ABCDEF':
    print("="*10,"Plate",k)
    for (r,c),(t,cf,rf) in sorted(labels[k].items()):
        print(f"  r={r:2d} c={c:2d} label={t!r} cf={cf} rf={rf}")
