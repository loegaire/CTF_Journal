import sys
from PIL import Image

base='/home/thinh/ctf/bypassctf/artifacts/openfiles/60/'
imgs=[Image.open(base+f'Patient_0{i}.png').convert('RGB') for i in (1,2,3,4)]
W,H=imgs[0].size
pxs=[im.load() for im in imgs]

# check r==g==b
rgb_same=True
for px in pxs:
    for y in range(0,H,37):
        for x in range(0,W,41):
            r,g,b=px[x,y]
            if not (r==g==b): rgb_same=False; break
print('all grayscale (r==g==b):', rgb_same)

# byte arrays of red channel
def chan(px):
    a=bytearray(W*H)
    i=0
    for y in range(H):
        for x in range(W):
            a[i]=px[x,y][0]; i+=1
    return a
arrs=[chan(px) for px in pxs]

def bits_to_bytes(bits):
    out=bytearray()
    for i in range(0,len(bits)-7,8):
        v=0
        for j in range(8): v=(v<<1)|bits[i+j]
        out.append(v)
    return bytes(out)

def show(tag, bits):
    b=bits_to_bytes(bits)
    pr=sum(1 for c in b if 32<=c<127)/max(1,len(b))
    if pr>0.75 or b'BY' in b or b'CTF' in b:
        print(tag, 'printable', round(pr,2), b[:100])
    return pr

# sweep bit planes 0..7 for each image and xor combos
import itertools
N=W*H
for plane in range(8):
    planes={}
    for idx,a in enumerate(arrs):
        planes[idx]=bytes(( (a[i]>>plane)&1 ) for i in range(N))
    # single
    for idx in range(4):
        show(f'img{idx+1} plane{plane}', planes[idx])
    # xor combos
    for comb in itertools.chain(itertools.combinations(range(4),2), itertools.combinations(range(4),3), [tuple(range(4))]):
        x=bytearray(N)
        for c in comb:
            p=planes[c]
            for i in range(N): x[i]^=p[i]
        show(f'xor{comb} plane{plane}', x)

# also average images
avg=bytearray(N)
for i in range(N):
    avg[i]=(arrs[0][i]+arrs[1][i]+arrs[2][i]+arrs[3][i])//4
for plane in range(8):
    show(f'avg plane{plane}', bytes(((avg[i]>>plane)&1) for i in range(N)))
# pairwise diff images
for a,b in itertools.combinations(range(4),2):
    d=bytearray(N)
    for i in range(N):
        d[i]=abs(arrs[a][i]-arrs[b][i])
    for plane in range(4):
        show(f'|img{a+1}-img{b+1}| plane{plane}', bytes(((d[i]>>plane)&1) for i in range(N)))
print('sweep done')
