from PIL import Image
import numpy as np
our=Image.open('artifacts/openfiles/71_wowww.png').convert('L')
src=Image.open('scratch/71/y1.jpg').convert('L')
W,H=src.size
ow,oh=our.size
sw=ow; sh=round(H*sw/W)
s=np.array(src.resize((sw,sh))).astype(float)
variants={'orig':our, 'flipH':our.transpose(Image.FLIP_LEFT_RIGHT), 'flipV':our.transpose(Image.FLIP_TOP_BOTTOM)}
for nm,v in variants.items():
    q=np.array(v).astype(float)
    best=(-1,0)
    for y in range(0, max(1,sh-oh+1), 4):
        c=np.corrcoef(q.flatten(), s[y:y+oh].flatten())[0,1]
        if c>best[0]: best=(c,y)
    print(nm, round(best[0],3), 'y', best[1])
# also try horizontal shifts at fixed scale: resize src to height oh
sw2=round(W*oh/H); sh2=oh
s2=np.array(src.resize((sw2,sh2))).astype(float)
for nm,v in variants.items():
    q=np.array(v).astype(float)
    best=(-1,0)
    for x in range(0, sw2-ow+1, 8):
        c=np.corrcoef(q.flatten(), s2[:, x:x+ow].flatten())[0,1]
        if c>best[0]: best=(c,x)
    print('h', nm, round(best[0],3), 'x', best[1], 'of', sw2-ow)
