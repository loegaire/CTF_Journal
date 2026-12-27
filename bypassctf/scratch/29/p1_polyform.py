import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, hashlib, itertools

# load record 1
from chainlib import unseal, parse_record
plain = unseal(1, b'DISPATCH-BAB24261FF450D5F0081B4FD9ED84EE549AB4F0EDC23AD2F')
title, arts = parse_record(1, plain)
obs = arts[0]['obs'][0]['json']
W,H = obs['width'], obs['height']
holes = set(tuple(h) for h in obs['holes'])
pieces = obs['pieces']; anchors = {k: tuple(v) for k,v in obs['anchors'].items()}
print("W,H",W,H,"holes",sorted(holes),"pieces",len(pieces))

def dihedral(cells):
    out=set()
    for k in range(4):
        pts=cells
        for _ in range(k):
            pts=[(c,-r) for r,c in pts]
        for flip in (0,1):
            q=[(r,-c) if flip else (r,c) for r,c in pts]
            minr=min(r for r,c in q); minc=min(c for r,c in q)
            out.add(tuple(sorted((r-minr,c-minc) for r,c in q)))
    return sorted(out)

placements={}
for pid, cells in pieces.items():
    cells=[tuple(x) for x in cells]
    ors=dihedral(cells)
    ar,ac = anchors[pid]
    pls=[]
    for shape in ors:
        h=max(r for r,c in shape); w=max(c for r,c in shape)
        for dr in range(-h, H):
            for dc in range(-w, W):
                pts=[(r+dr,c+dc) for r,c in shape]
                if any(r<0 or r>=H or c<0 or c>=W or (r,c) in holes for r,c in pts): continue
                if (ar,ac) not in pts: continue
                mask=0
                for r,c in pts: mask |= 1<<(r*W+c)
                pls.append((mask, tuple(sorted(pts)), shape, (dr,dc)))
    # dedupe
    seen=set(); uniq=[]
    for p in pls:
        if p[0] in seen: continue
        seen.add(p[0]); uniq.append(p)
    placements[pid]=uniq
    print(pid, "size", len(cells), "placements", len(uniq))

full=0
for r in range(H):
    for c in range(W):
        if (r,c) not in holes: full |= 1<<(r*W+c)
print("full cells", bin(full).count('1'))

ids=sorted(pieces.keys())
# order by fewest placements
order=sorted(ids, key=lambda p: len(placements[p]))
sols=[]
def search(i, used, chosen):
    if i==len(order):
        if used==full: sols.append(dict(chosen))
        return
    pid=order[i]
    for mask,pts,shape,off in placements[pid]:
        if mask & used: continue
        chosen[pid]=pts
        search(i+1, used|mask, chosen)
        del chosen[pid]
search(0,0,{})
print("solutions:", len(sols))
def canon(sol):
    parts=[]
    for pid in sorted(sol):
        pts=sol[pid]
        parts.append(pid+":"+",".join(f"{r}.{c}" for r,c in sorted(pts)))
    return "|".join(parts)
for s in sols[:3]:
    ans=canon(s)
    h=hashlib.sha256(ans.encode()).hexdigest()
    print("ans len",len(ans),"sha",h, "MATCH" if h==obs.get('answer_sha256') else "")
    print(ans[:300])
if sols:
    open('p1_polyform_ans.txt','w').write(canon(sols[0]))
