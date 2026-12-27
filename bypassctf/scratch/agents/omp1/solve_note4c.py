#!/usr/bin/env python3
"""note4 exact: DFS over rows in canonical order with projection-bounds + column pruning,
repair of bg_6 rollback bug, and canonical row order (needed for col totals)."""
import json, itertools, sys
note=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/note4.json"))
ev={e["name"]:e.get("json") for e in note["evidence"]}
pj=ev["projection.json"]
rt=pj["row_totals"]; ct=pj["column_totals"]; ms=pj["measurements"]; faults=pj["faults"]
projs=[(m["id"], m["mask"], m["reading"]) for m in ms]
P=len(projs)

# per projection per row: map from row-option tuple to contribution.
# Instead of per-option dict (580 options x 60 projs x 6 rows ok), compute on the fly.
masks=[mask for _,mask,_ in projs]
rds=[rd for _,_,rd in projs]
rowcoef=[[[mask[r*6+c] for c in range(6)] for r in range(6)] for mask in masks]
# suffix bounds per projection
bounds=[]
for mask in masks:
    per=[]
    for r in range(6):
        coefs=[mask[r*6+c] for c in range(6) if mask[r*6+c]]
        lo=sum(min(0,c*3) for c in coefs); hi=sum(max(0,c*3) for c in coefs)
        per.append((lo,hi))
    suf=[(0,0)]*7
    for r in range(5,-1,-1):
        suf[r]=(suf[r+1][0]+per[r][0], suf[r+1][1]+per[r][1])
    bounds.append(suf)

rows_opts=[[c for c in itertools.product(range(4), repeat=6) if sum(c)==rt[r]] for r in range(6)]
# Precompute for each row r, each option: contribution vector to all projections (P ints)
contrib=[]
for r in range(6):
    per_opt={}
    for opt in rows_opts[r]:
        vec=[sum(rowcoef[i][r][c]*opt[c] for c in range(6)) for i in range(P)]
        per_opt[opt]=vec
    contrib.append(per_opt)

sys.setrecursionlimit(100000)
best=[None]

def rec(r, cells, partial, hopeless):
    if best[0] is not None: return
    if r==6:
        if hopeless<=faults:
            badids=[projs[i][0] for i in range(P) if partial[i]!=rds[i]]
            if len(badids)<=faults:
                best[0]=(cells[:], badids)
        return
    for opt in rows_opts[r]:
        vec=contrib[r][opt]
        newh=0
        newpartial=[0]*P
        dead=False
        for i in range(P):
            p=partial[i]+vec[i]
            newpartial[i]=p
            lo=p+bounds[i][r+1][0]; hi=p+bounds[i][r+1][1]
            if not (lo<=rds[i]<=hi):
                newh+=1
                if newh>faults: dead=True; break
        if dead: continue
        # column totals prune
        base=r*6
        alive=True
        for c in range(6):
            cs=sum(cells[k][c] for k in range(r))+opt[c]
            rem=5-r
            if cs>ct[c] or cs+rem*3<ct[c]: alive=False; break
        if not alive: continue
        rec(r+1, cells+[opt], newpartial, newh)
        if best[0] is not None: return

rec(0, [], [0]*P, 0)
print("found:", best[0] is not None)
if best[0]:
    cells,v=best[0]
    flat=[v2 for row in cells for v2 in row]
    cols=[sum(flat[r*6+c] for r in range(6)) for c in range(6)]
    rows_chk=[sum(flat[r*6:(r+1)*6]) for r in range(6)]
    print("rows ok:", rows_chk==rt, "cols ok:", cols==ct)
    ans="".join(map(str,flat))+"|"+",".join(sorted(v))
    open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/note4_answer.txt","w").write(ans)
    print("ANSWER4:", ans)
