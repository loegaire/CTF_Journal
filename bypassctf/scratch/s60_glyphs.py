from PIL import Image
im=Image.open("/home/thinh/ctf/bypassctf/scratch/s60_xor4_p0_full.png")
W,H=im.size
px=im.load()

def bands(y0,y1):
    rows=[sum(1 for x in range(W) if px[x,y]) for y in range(y0,y1)]
    out=[]; inb=False
    for i,v in enumerate(rows):
        if v and not inb: st=i; inb=True
        if not v and inb: out.append((y0+st,y0+i)); inb=False
    if inb: out.append((y0+st,y1))
    return out

def glyphs(a,b):
    cols=[sum(1 for y in range(a,b) if px[x,y]) for x in range(W)]
    segs=[]; ins=False
    for x,v in enumerate(cols):
        if v and not ins: st=x; ins=True
        if not v and ins: segs.append((st,x)); ins=False
    if ins: segs.append((st,W))
    out=[]
    for x0,x1 in segs:
        bm=tuple("".join('#' if px[x,y] else '.' for x in range(x0,x1)) for y in range(a,b))
        out.append((x0,x1,bm))
    return out

# cluster main vocab lines: bands with height 25..35
all_bands=bands(150,1024)
vocab_bands=[(a,b) for a,b in all_bands if 25<=(b-a)<=35]
print("vocab bands:", len(vocab_bands))
clusters={}
order=[]
for bi,(a,b) in enumerate(vocab_bands):
    gl=glyphs(a,b)
    for gi,(x0,x1,bm) in enumerate(gl):
        key=bm
        if key not in clusters:
            clusters[key]=len(clusters)
            order.append(key)
print("distinct glyph shapes:", len(clusters))
for idx,key in enumerate(order):
    w=len(key[0])
    print(f"--- glyph {idx} ({w}x{len(key)}) ---")
    for row in key:
        print(row)
