import json, sys
from collections import defaultdict
o=json.load(open('scratch/54/page18/foundry.json'))
W,H=o['width'],o['height']; holes=set(map(tuple,o['holes'])); pieces=o['pieces']; anchors={k:tuple(v) for k,v in o['anchors'].items()}
board={(a,b) for a in range(H) for b in range(W)}-holes
cells=sorted(board); cidx={c:i for i,c in enumerate(cells)}
print("board cells",len(cells))
def orientations(local):
    out=set()
    for refl in [False,True]:
        for rot in range(4):
            pts=[]
            for (a,b) in local:
                x,y=a,b
                if refl: x=-x
                for _ in range(rot): x,y=-y,x
                pts.append((x,y))
            minx=min(p[0] for p in pts); miny=min(p[1] for p in pts)
            out.add(tuple(sorted((x-minx,y-miny) for x,y in pts)))
    return out
placements={}
for pid,local in pieces.items():
    anc=anchors[pid]
    ps=set()
    for ori in orientations(local):
        maxa=max(p[0] for p in ori); maxb=max(p[1] for p in ori)
        for da in range(H-maxa):
            for db in range(W-maxb):
                cov=frozenset((da+a,db+b) for a,b in ori)
                if cov<=board and anc in cov:
                    mask=0
                    for c in cov: mask|=1<<cidx[c]
                    ps.add(mask)
    placements[pid]=sorted(ps)
    print(pid,"placements",len(placements[pid]))
full=(1<<len(cells))-1
solutions=[]
nodes=0
pids=sorted(pieces)
def dfs(covered, remaining, chosen):
    global nodes
    nodes+=1
    if not remaining:
        if covered==full:
            solutions.append(dict(chosen))
        return
    if len(solutions)>50: return
    # MRV: pick piece with fewest compatible placements
    bestp=None; bestopts=None
    for p in remaining:
        opts=[m for m in placements[p] if not (m & covered)]
        if not opts: return
        if bestopts is None or len(opts)<len(bestopts):
            bestp=p; bestopts=opts
            if len(opts)==1: break
    rest=[p for p in remaining if p!=bestp]
    for m in bestopts:
        chosen[bestp]=m
        dfs(covered|m, rest, chosen)
        del chosen[bestp]
dfs(0,pids[:],{})
print("nodes",nodes,"solutions",len(solutions))
for si,sol in enumerate(solutions[:5]):
    parts=[]
    for pid in sorted(pieces):
        m=sol[pid]
        cov=[cells[i] for i in range(len(cells)) if (m>>i)&1]
        parts.append(pid+":"+",".join(f"{a}.{b}" for a,b in cov))
    ans="|".join(parts)
    print("SOL",si,ans[:300],"...")
    open(f'scratch/54/page18/sol{si}.json','w').write(json.dumps({pid:[list(cells[i]) for i in range(len(cells)) if (sol[pid]>>i)&1] for pid in sorted(pieces)}))
