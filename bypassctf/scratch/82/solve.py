from PIL import Image
import numpy as np, re, glob, os
imgs=sorted(glob.glob('artifacts/extracted/82/handout/*.png'))
# Determine chain by right->left edge MAE: i -> am -> a -> good -> boy
order=['i','am','a','good','boy']
ims=[Image.open(f'artifacts/extracted/82/handout/{n}.png').convert('RGB') for n in order]
H=ims[0].height; W=sum(im.width for im in ims)
out=Image.new('RGB',(W,H)); x=0
for im in ims: out.paste(im,(x,0)); x+=im.width
arr=np.asarray(out).astype(np.uint8).reshape(-1,3)
bits=((arr>>0)&1).reshape(-1)
b=bits[:len(bits)//8*8].reshape(-1,8)
vals=(b*(1<<(7-np.arange(8)))).sum(axis=1)
data=bytes(vals.astype(np.uint8))
msg=re.search(rb'BYPASS_CTF\{[^}]+\}',data).group(0).decode()
print(msg)
