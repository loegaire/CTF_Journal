import sys
from PIL import Image

base='/home/thinh/ctf/bypassctf/artifacts/openfiles/60/'
imgs=[Image.open(base+f'Patient_0{i}.png') for i in (1,2,3,4)]
W,H=imgs[0].size
print('size',W,H)

# LSB arrays as bytes per pixel
lsbs=[]
for im in imgs:
    px=im.convert('RGB').load()
    arr=bytearray()
    for y in range(H):
        for x in range(W):
            r,g,b=px[x,y]
            arr.append(((r&1)<<2)|((g&1)<<1)|(b&1))
    lsbs.append(arr)

# quick look: XOR all four lsb arrays, pack bits
def bits_to_bytes(bits):
    out=bytearray()
    for i in range(0,len(bits)-7,8):
        v=0
        for j in range(8): v=(v<<1)|bits[i+j]
        out.append(v)
    return bytes(out)

def try_xor(arrays, name):
    n=len(arrays[0])
    x=bytearray(n)
    for i in range(n):
        v=0
        for a in arrays: v^=a[i]
        x[i]=v
    # try reading as bit-planes: bit0 of each pixel, ... just dump bytes of low bit of each channel
    flat=[]
    for v in x:
        flat.append(v&1)
    b=bits_to_bytes(flat)
    # count printable
    pr=sum(1 for c in b if 32<=c<127)
    return pr, b[:80]

# individual lsb1 planes
for idx,arr in enumerate(lsbs):
    for ch,sh in ((0,2),(1,1),(2,0)):
        bits=[(v>>sh)&1 for v in arr]
        b=bits_to_bytes(bits)
        pr=sum(1 for c in b if 32<=c<127)
        print(f'img{idx+1} ch{ch}: printable {pr}/{len(b)} head={b[:40]!r}')
