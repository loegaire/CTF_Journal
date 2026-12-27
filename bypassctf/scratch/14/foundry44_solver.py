import re, json, time
from collections import defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_044.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
W=j['width']; H=j['height']; holes=set(tuple(h) for h in j['holes']); pieces=j['pieces']; anchors=j['anchors']
print("board",W,H,"holes",len(holes),"pieces",len(pieces))
print("anchor keys match",set(anchors)==set(pieces))
def transforms(shape):
    out=set()
    for refl in (False,True):
        pts=[(r,-c) if refl else (r,c) for r,c in shape]
        for rot in range(4):
            # rotate current pts 90 deg: (r,c)->(c,-r)
            if rot>0:
                pts=[(c,-r) for r,c in pts]
            minr=min(r for r,c in pts); minc=min(c for r,c in pts)
            norm=frozenset((r-minr,c-minc) for r,c in pts)
            out.add(norm)
    return out
placements={}
for pid,shape in pieces.items():
    ar,ac=anchors[pid]
    pls=set()
    for V in transforms(shape):
        for vr,vc in V:
            tr=ar-vr; tc=ac-vc
            cells=tuple(sorted((r+tr,c+tc) for r,c in V))
            ok=True
            for r,c in cells:
                if not (0<=r<H and 0<=c<W) or (r,c) in holes: ok=False; break
            if ok: pls.add(cells)
    placements[pid]=sorted(pls)
    print(pid,"size",len(shape),"nplacements",len(pls))
# build board cells
cells=[(r,c) for r in range(H) for c in range(W) if (r,c) not in holes]
print("board cells",len(cells))
cell_idx={cell:i for i,cell in enumerate(cells)}
pids=sorted(pieces)
# convert placements to masks
plist={pid:[(sum(1<<cell_idx[cell] for cell in cells_), cells_) for cells_ in placements[pid]] for pid in pids}
# cell cover lists
cover=defaultdict(list)
for pid in pids:
    for mask,cs in plist[pid]:
        for cell in cs:
            cover[cell_idx[cell]].append((pid,mask,cs))
print("avg cover per cell",sum(len(v) for v in cover.values())/len(cells))
# DFS
nodes=0; sol=None; t0=time.time()
fullmask=(1<<len(cells))-1
def dfs(used_mask, used_pieces, assignment, depth=0):
    global nodes, sol
    nodes+=1
    if used_mask==fullmask:
        return assignment[:]  # all cells covered; since placements disjoint and total area equals board, all pieces must be used
    # pick uncovered cell with fewest compatible placements
    best=None
    rem=fullmask & ~used_mask
    x=rem
    while x:
        lsb=x&-x; ci=lsb.bit_length()-1; x-=lsb
        opts=[]
        for pid,mask,cs in cover[ci]:
            if used_pieces>>pids.index(pid)&1: continue
            if mask & used_mask: continue
            opts.append((pid,mask,cs))
        if not opts: return None
        if best is None or len(opts)<best[0]: best=(len(opts),ci,opts)
        if best[0]==1: break
    if best is None: return None
    _,ci,opts=best
    for pid,mask,cs in opts:
        pi=pids.index(pid)
        res=dfs(used_mask|mask, used_pieces|(1<<pi), assignment+[(pid,cs)], depth+1)
        if res is not None: return res
    return None
sol=dfs(0,0,[])
print("nodes",nodes,"time",round(time.time()-t0,2),"solved",sol is not None)
if sol:
    assign=dict(sol)
    print("pieces assigned",len(assign),"pids",sorted(assign)==pids)
    # verify cover cells exactly
    allc=[cell for pid,cs in assign.items() for cell in cs]
    print("total cells",len(allc),"unique",len(set(allc)),"equals board",set(allc)==set(cells))
    # build answer ID order
    parts=[]
    for pid in pids:
        cs=sorted(assign[pid])
        parts.append(f"{pid}:"+','.join(f"{r}.{c}" for r,c in cs))
    ans='|'.join(parts)
    print("ANSWER len",len(ans))
    print(ans)
    open('foundry44_answer.txt','w').write(ans)
