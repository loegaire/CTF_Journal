from PIL import Image
im=Image.open("/home/thinh/ctf/bypassctf/scratch/s60_xor4_p0_full.png")
W,H=im.size
px=im.load()

def lines_from(y0,y1):
    # segment columns rows into lines by horizontal projection
    rows=[sum(1 for x in range(W) if px[x,y]) for y in range(y0,y1)]
    bands=[]; inb=False
    for i,v in enumerate(rows):
        if v and not inb: st=i; inb=True
        if not v and inb: bands.append((y0+st, y0+i)); inb=False
    if inb: bands.append((y0+st, y1))
    return bands

bands=lines_from(150, 1024)
print("bands:", [(a,b,b-a) for a,b in bands])

def glyphs_in_line(a,b):
    # column projection within the line band
    cols=[]
    for x in range(W):
        cols.append(sum(1 for y in range(a,b) if px[x,y]))
    segs=[]; ins=False
    for x,v in enumerate(cols):
        if v and not ins: st=x; ins=True
        if not v and ins: segs.append((st,x)); ins=False
    if ins: segs.append((st,W))
    return segs

def bitmap(a,b,x0,x1):
    return tuple("".join('#' if px[x,y] else '.' for x in range(x0,x1)) for y in range(a,b))

for bi,(a,b) in enumerate(bands):
    segs=glyphs_in_line(a,b)
    widths=[x1-x0 for x0,x1 in segs]
    print(f"band {bi} y={a}-{b} h={b-a}: {len(segs)} glyph segs, widths min/max={min(widths) if widths else 0}/{max(widths) if widths else 0}")
