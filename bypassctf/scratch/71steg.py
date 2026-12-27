from PIL import Image
import numpy as np, zlib, re
im=Image.open('artifacts/openfiles/71_wowww.png')
print(im.mode, im.size)
a=np.array(im)
print('shape', a.shape)
if a.ndim==3 and a.shape[2]==4:
    al=a[:,:,3]
    print('alpha unique', np.unique(al)[:10], 'min', al.min(), 'max', al.max(), 'mean', al.mean())
rgb=np.array(im.convert('RGB')).astype(np.uint8)
bits=np.bitwise_and(rgb,1).flatten()
packed=np.packbits(bits).tobytes()
print('lsb head', packed[:32])
print('zlib', len(zlib.compress(packed,9)))
print('printable', sum(32<=c<127 for c in packed[:4000])/4000)
data=open('artifacts/openfiles/71_wowww.png','rb').read()
for m in re.finditer(rb'[ -~]{6,}', data[:600]):
    print('hdr', m.group()[:60])
print('size', len(data))
