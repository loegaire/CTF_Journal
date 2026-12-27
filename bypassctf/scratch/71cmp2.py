from PIL import Image
import numpy as np
our=Image.open('artifacts/openfiles/71_wowww.png').convert('L')
src=Image.open('scratch/71/y1.jpg').convert('L')
W,H=src.size
ow,oh=our.size
sw=ow
sh=round(H*sw/W)
s=np.array(src.resize((sw,sh))).astype(float)
q=np.array(our).astype(float)
if sh>=oh:
    best=(-1,0)
    for y in range(0, sh-oh+1):
        a=q.flatten(); b=s[y:y+oh].flatten()
        c=np.corrcoef(a,b)[0,1]
        if c>best[0]: best=(c,y)
    print('full-width slide best corr', round(best[0],4), 'at y', best[1], 'of', sh-oh)
else:
    print('src too short')
# Also try scaling our to src full width exactly already done. Try src scaled so heights match:
sh2=oh; sw2=round(W*sh2/H)
s2=np.array(src.resize((sw2,sh2))).astype(float)
if sw2>=ow:
    best=(-1,0)
    for x in range(0, sw2-ow+1, 4):
        c=np.corrcoef(q.flatten(), s2[:, x:x+ow].flatten())[0,1]
        if c>best[0]: best=(c,x)
    print('height-match slide best corr', round(best[0],4), 'at x', best[1])
