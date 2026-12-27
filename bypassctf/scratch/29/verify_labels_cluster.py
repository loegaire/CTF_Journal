from PIL import Image
import numpy as np
from collections import defaultdict
im = np.array(Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('RGB')).astype(int)
WHITE=np.array((251,248,235))
# boxes known from plates11 listing: re-derive via white components per plate cell
PL={'A':(1020,112),'B':(1308,112),'C':(1596,112),'D':(1020,438),'E':(1308,438),'F':(1596,438)}
boxes=[]
for pl,(x0,y0) in PL.items():
    for r in range(11):
        for c in range(11):
            blk=im[y0+r*25:y0+r*25+25, x0+c*25:x0+c*25+25]
            nw=(np.abs(blk-WHITE).sum(axis=2)<40).sum()
            if nw>80:
                boxes.append((pl,r,c))
print("boxes found:",len(boxes))
# extract the 16x12 white box region exactly: find white bbox inside cell
clusters={}
reps={}
for pl,r,c in boxes:
    x0,y0=PL[pl]; cx,cy=x0+c*25,y0+r*25
    cell=im[cy:cy+25, cx:cx+25]
    mask=(np.abs(cell-WHITE).sum(axis=2)<40)
    ys,xs=np.where(mask)
    y0b,y1b,x0b,x1b=ys.min(),ys.max(),xs.min(),xs.max()
    crop=cell[y0b:y1b+1, x0b:x1b+1]
    key=(crop.shape, crop.tobytes())
    clusters.setdefault(key,[]).append((pl,r,c))
    reps[key]=((cx+x0b,cy+y0b,cx+x1b,cy+y1b))
print("clusters:",len(clusters))
items=sorted(clusters.items(), key=lambda kv:-len(kv[1]))
for i,(k,members) in enumerate(items):
    print(f"cluster {i}: size={len(members)} bbox={reps[k]} members={members[:6]}")
# montage: one crop per cluster, upscaled 8x
tiles=[]
for i,(k,members) in enumerate(items):
    x0,y0,x1,y1=reps[k]
    t=Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').crop((x0-1,y0-1,x1+2,y1+2))
    tiles.append(t.resize((t.width*8,t.height*8), Image.LANCZOS))
W=sum(t.width for t in tiles)+10*len(tiles); H=max(t.height for t in tiles)
out=Image.new('RGB',(W,H),(255,255,255)); x=0
for t in tiles: out.paste(t,(x,0)); x+=t.width+10
out.save('label_clusters.png')
