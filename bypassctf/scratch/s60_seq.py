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
    return out

def glyphs(a,b):
    cols=[sum(1 for y in range(a,b) if px[x,y]) for x in range(W)]
    segs=[]; ins=False
    for x,v in enumerate(cols):
        if v and not ins: st=x; ins=True
        if not v and ins: segs.append((st,x)); ins=False
    out=[]
    for x0,x1 in segs:
        bm=tuple("".join('#' if px[x,y] else '.' for x in range(x0,x1)) for y in range(a,b))
        out.append((x0,x1,bm))
    return out

ab=bands(150,1024)
vocab_bands=[(a,b) for a,b in ab if 25<=(b-a)<=35]
cluster={}; order=[]
seqs=[]
for bi,(a,b) in enumerate(vocab_bands):
    gl=glyphs(a,b)
    seq=[]; gaps=[]
    prev=None
    for x0,x1,bm in gl:
        if prev is not None: gaps.append(x0-prev)
        prev=x1
        if bm not in cluster:
            cluster[bm]=len(cluster); order.append(bm)
        seq.append(cluster[bm])
    seqs.append((seq,gaps))
print("glyph seq per line (id gaps>gaps):")
for bi,(seq,gaps) in enumerate(seqs):
    parts=[]
    for i,g in enumerate(seq):
        parts.append(str(g))
        if i<len(gaps): parts.append(' ' if gaps[i]>16 else '')
    print(bi, ''.join(parts))
print("gap sizes line0:", seqs[0][1])
# dump glyph arts trimmed
with open('/home/thinh/ctf/bypassctf/scratch/s60_glyph_arts.txt','w') as f:
    for idx,bm in enumerate(order):
        rows=[r for r in bm]
        # trim empty top/bottom
        nz=[i for i,r in enumerate(rows) if '#' in r]
        a0,a1=min(nz),max(nz)+1
        f.write(f"=== G{idx} w={len(rows[0])} h={a1-a0} ===\n")
        for r in rows[a0:a1]: f.write(r+"\n")
print("arts dumped")
