from PIL import Image
import numpy as np
src=Image.open('scratch/71/y1.jpg').convert('L')
our=Image.open('artifacts/openfiles/71_wowww.png').convert('L')
W,H=src.size
# scale our to width w for a set of widths, slide
q0=our
best=(-1,None)
for w in range(800, 1921, 100):
    h=int(w*our.height/our.width)
    if h>H: continue
    q=np.array(q0.resize((96,int(96*our.height/our.width)))).astype(float)
    s=np.array(src.resize((96, int(96*H/W)))).astype(float)
    hh=q.shape[0]
    for y in range(0, s.shape[0]-hh+1):
        d=np.corrcoef(q.flatten(), s[y:y+hh].flatten())[0,1]
        if d>best[0]:
            best=(d,(w,y,hh,s.shape[0]))
print('coarse best (corr, (scaleW, y_row, hh, srcH)):', best)
# also try horizontal flips / other file y2
