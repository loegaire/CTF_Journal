import json, collections, sys
f=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq19_foundry.json'))
W=f['width']; H=f['height']; holes=set(tuple(h) for h in f['holes'])
pieces=f['pieces']; anchors={k:tuple(v) for k,v in f['anchors'].items()}
print("W,H",W,H,"holes",holes,"npieces",len(pieces),"sum sizes",sum(len(v) for v in pieces.values()),"free cells",W*H-len(holes))
print("anchors sample",list(anchors.items())[:3])
allcells=[(r,c) for r in range(H) for c in range(W) if (r,c) not in holes]
cellidx={cell:i for i,cell in enumerate(allcells)}
def variants(cells):
    out=set()
    for (r,c) in cells:
        for (a,b) in [(r,c),(r,-c),(-r,c),(-r,-c),(c,r),(c,-r),(-c,r),(-c,-r)]:
            pass
    # generate via matrices
    for sw in (False,True):
        for s1 in (1,-1):
            for s2 in (1,-1):
                pts=[]
                for (r,c) in cells:
                    if not sw: pts.append((s1*r, s2*c))
                    else: pts.append((s1*c, s2*r))
                mr=min(p[0] for p in pts); mc=min(p[1] for p in pts)
                out.add(tuple(sorted((p[0]-mr,p[1]-mc) for p in pts)))
    return out
placements={}  # id -> list of (tuple cells) and mask
for pid,cells in pieces.items():
    vs=variants([tuple(x) for x in cells])
    pls=[]
    ar,ac=anchors[pid]
    for v in vs:
        for dr in range(-min(r for r,c in v), H-min(r for r,c in v)):
            for dc in range(-min(c for r,c in v), W-min(c for r,c in v)):
                cellsg=tuple(sorted((r+dr,c+dc) for r,c in v))
                if any(not(0<=r<H and 0<=c<W) for r,c in cellsg): continue
                if any((r,c) in holes for r,c in cellsg): continue
                if (ar,ac) not in cellsg: continue
                pls.append(cellsg)
    pls=list(dict.fromkeys(pls))
    placements[pid]=pls
print("placements per piece:",{k:len(v) for k,v in placements.items()})
print("total placements",sum(len(v) for v in placements.values()))
# exact cover backtracking
cell_to_pls=collections.defaultdict(list)  # cell -> list of (pid, cells)
for pid,pls in placements.items():
    for cells in pls:
        for cell in cells:
            cell_to_pls[cell].append((pid,cells))
# order pieces for search; choose most constrained
pids=sorted(pieces.keys())
used=set(); cover={}; sols=[]
def solve(covered_mask, assigned):
    if len(assigned)==len(pids):
        sols.append(dict(assigned)); return
    # choose uncovered cell with fewest placements among unused pieces
    best=None
    for cell,idx in cellidx.items():
        if covered_mask>>idx &1: continue
        opts=[(pid,cells) for pid,cells in cell_to_pls[cell] if pid not in assigned]
        if not opts: return
        if best is None or len(opts)<len(best[1]): best=(cell,opts)
        if len(opts)==1: break
    if best is None: return
    cell,opts=best
    for pid,cells in opts:
        if pid in assigned: continue
        m=0; ok=True
        for cc in cells:
            b=1<<cellidx[cc]
            if covered_mask & b: ok=False; break
            m|=b
        if not ok: continue
        assigned[pid]=cells
        solve(covered_mask|m, assigned)
        del assigned[pid]
        if len(sols)>2: return
sys.setrecursionlimit(10000)
solve(0,{})
print("solutions found:",len(sols))
if sols:
    sol=sols[0]
    for pid in pids: print(pid,sol[pid])
    def fmt_order(sol, swap=False):
        parts=[]
        for pid in sorted(sol):
            cells=sol[pid]
            if swap: cells=[(c,r) for r,c in cells]
            cells=sorted(cells, key=lambda x:(x[0],x[1]))
            parts.append(pid+':'+','.join(f"{r}.{c}" for r,c in cells))
        return '|'.join(parts)
    a1=fmt_order(sol,False); a2=fmt_order(sol,True)
    print("CAND1:",a1[:200]); print("CAND2:",a2[:200])
    open('/home/thinh/ctf/bypassctf/scratch/21/seq19_foundry_answer_c1.txt','w').write(a1)
    open('/home/thinh/ctf/bypassctf/scratch/21/seq19_foundry_answer_c2.txt','w').write(a2)
