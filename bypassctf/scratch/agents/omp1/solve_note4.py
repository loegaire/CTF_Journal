#!/usr/bin/env python3
import json, itertools, sys
from functools import lru_cache
note=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/note4.json"))
ev={e["name"]:e.get("json") for e in note["evidence"]}
pj=ev["projection.json"]
rt=pj["row_totals"]; ct=pj["column_totals"]
ms=pj["measurements"]; faults=pj["faults"]
projs=[(m["id"], m["mask"], m["reading"]) for m in ms]
N=36
# Precompute per-projection row slices: coefficients per row (6 cells)
proj_rows=[]  # per projection: list of 6 lists (coeffs per column) + reading
for pid,mask,rd in projs:
    rows=[[mask[r*6+c] for c in range(6)] for r in range(6)]
    proj_rows.append((pid, rows, rd))
touch=[max({r for r in range(6) if any(rows[r])}, default=-1) for _,rows,_ in proj_rows]
check_at=[[] for _ in range(7)]
for pi,(pid,rows,rd) in enumerate(proj_rows):
    check_at[touch[pi]+1].append(pi)
for k in range(1,7): check_at[k]=sorted(set(check_at[k])|set(check_at[k-1]))
rows_opts=[[c for c in itertools.product(range(4), repeat=6) if sum(c)==rt[r]] for r in range(6)]
# order rows by fewest options to cut branching: but projections index rows canonically.
# Keep canonical order; prune by counts.
sys.setrecursionlimit(100000)
best=None
def dfs(r, cells, cum):
    global best
    if best is not None: return
    if r==6:
        v=[]
        for pid,mask,rd in projs:
            s=sum(mk*cv for mk,cv in zip(mask,cells))
            if s!=rd: v.append(pid)
        if len(v)<=faults: best=(cells,v)
        return
    for opt in rows_opts[r]:
        nc=cells+list(opt)
        b=0; alive=True
        # check projections that become fully determined at row r
        for pi in check_at[r+1]:
            pid,rows,rd=proj_rows[pi]
            s=0
            for rr in range(r+1):
                row=rows[rr]
                if any(row):
                    base=rr*6
                    s+=sum(row[c]*nc[base+c] for c in range(6) if row[c])
            if s!=rd:
                b+=1
                if b>faults: alive=False; break
        # column totals prune
        if alive:
            cols=[0]*6
            for rr in range(r+1):
                base=rr*6
                for c in range(6): cols[c]+=nc[base+c]
            rem=6-(r+1)
            for c in range(6):
                if cols[c]>ct[c] or cols[c]+rem*3<ct[c]: alive=False; break
        if alive:
            dfs(r+1, nc, b)
            if best is not None: return
dfs(0, [], 0)
print("found:", best is not None)
if best:
    cells,v=best
    ans="".join(map(str,cells))+"|"+",".join(sorted(v))
    open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/note4_answer.txt","w").write(ans)
    print("ANSWER4:", ans)
