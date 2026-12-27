from PIL import Image
im=Image.open("/home/thinh/ctf/bypassctf/artifacts/openfiles/64_The_Brick_Tax.png").convert("L")
W,H=im.size
px=im.load()
TH=140

def lines_in_band(y0,y1):
    rows=[sum(1 for x in range(W) if px[x,y]>TH) for y in range(y0,y1)]
    out=[]; inb=False
    for i,v in enumerate(rows):
        if v>3 and not inb: st=i; inb=True
        if v<=3 and inb:
            if i-st>25: out.append((y0+st,y0+i))
            inb=False
    if inb: out.append((y0+st,y1))
    return out

def glyphs(a,b):
    cols=[sum(1 for y in range(a,b) if px[x,y]>TH) for x in range(W)]
    segs=[]; ins=False
    for x,v in enumerate(cols):
        if v and not ins: st=x; ins=True
        if not v and ins:
            if x-st>3: segs.append((st,x))
            ins=False
    out=[]
    for x0,x1 in segs:
        # normalize: crop to bounding box, resize to 20x24 for clustering
        ys=[y for y in range(a,b) if any(px[x,y]>TH for x in range(x0,x1))]
        if not ys: continue
        g=im.crop((x0,min(ys),x1,max(ys)+1)).resize((16,24))
        bm=tuple("".join("#" if g.getpixel((x,y))>120 else "." for x in range(16)) for y in range(24))
        out.append((x0,x1,min(ys),max(ys)+1,bm))
    return out

all_lines=[]
for (y0,y1) in [(0,260),(1640,2118)]:
    for (a,b) in lines_in_band(y0,y1):
        all_lines.append((a,b))
print("caption lines:", all_lines)
cluster={}; reps=[]
seqs=[]
for (a,b) in all_lines:
    gl=glyphs(a,b)
    seq=[]
    prev=None
    for x0,x1,ytop,ybot,bm in gl:
        gap = (x0-prev) if prev is not None else 999
        if bm not in cluster:
            cluster[bm]=len(cluster); reps.append(bm)
        seq.append((cluster[bm], gap, x0))
        prev=x1
    seqs.append(seq)
print("distinct letter shapes:", len(reps))
for li,seq in enumerate(seqs):
    s=""
    for cid,gap,x0 in seq:
        if gap>60 and s: s+=" | "
        elif gap>25 and s: s+=" "
        s+=f"<{cid}>"
    print(f"line {li}: {s}")
with open('/home/thinh/ctf/bypassctf/scratch/s64_letter_arts.txt','w') as f:
    for i,bm in enumerate(reps):
        f.write(f"=== L{i} ===\n")
        for r in bm: f.write(r+"\n")
