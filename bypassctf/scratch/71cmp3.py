from PIL import Image
import numpy as np
our=Image.open('artifacts/openfiles/71_wowww.png').convert('L')
q0=np.array(our.resize((160,62))).astype(float)
def trymatch(path):
    src=Image.open(path).convert('L')
    W,H=src.size
    sw=160; sh=round(H*sw/W)
    s=np.array(src.resize((sw,sh))).astype(float)
    if sh<62: return
    best=(-1,0)
    for y in range(0, sh-62+1):
        c=np.corrcoef(q0.flatten(), s[y:y+62].flatten())[0,1]
        if c>best[0]: best=(c,y)
    print(path, 'best', round(best[0],3), 'y', best[1])
    # flips
    for name, q in (('flipH', np.fliplr(q0)), ('flipV', np.flipud(q0)), ('rot180', np.flipud(np.fliplr(q0)))):
        best=(-1,0)
        for y in range(0, sh-62+1):
            c=np.corrcoef(q.flatten(), s[y:y+62].flatten())[0,1]
            if c>best[0]: best=(c,y)
        print('  ',name, round(best[0],3), 'y', best[1])
for p in ('scratch/71/y1.jpg','scratch/71/y2.jpg'):
    trymatch(p)
