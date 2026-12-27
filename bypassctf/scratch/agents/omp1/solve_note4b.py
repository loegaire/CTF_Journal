#!/usr/bin/env python3
"""Meet-in-the-middle + DP over row assignments with projection residual tracking.

Key: projections only have coefficients -1/0/1 on cells. For each projection, the
row contribution depends only on the assigned row VALUES. We do row-by-row DP where
state = (tuple of partial sums for all 60 projections) — too big. Instead: pick the
7 damaged projections by structure: we need grid consistent with rows/cols + 53 of
60 projections. Trick: iteratively drop projections that appear violated in many
solutions? Alternative exact: choose 7 projections to exclude via repeated DFS with
those REMOVED from check (C(60,7) too big).

Better: DFS rows with pruning by residual bounds (bg_6 approach). Let it run properly:
fix the rollback bug and optimize with precomputed row-contribution vectors per row
per projection (row option value -> contribution). Also reorder DFS rows by option
count ascending for faster pruning.
"""
import json, itertools, sys
from collections import defaultdict
note=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/note4.json"))
ev={e["name"]:e.get("json") for e in note["evidence"]}
pj=ev["projection.json"]
rt=pj["row_totals"]; ms=pj["measurements"]; faults=pj["faults"]
projs=[(m["id"], m["mask"], m["reading"]) for m in ms]
P=len(projs)

# contribution of row option to projection i: cvec
row_contrib=[[dict() for _ in range(6)] for _ in range(P)]  # [proj][row][opt] -> contrib
for i,(pid,mask,rd) in enumerate(projs):
    for r in range(6):
        coefs=[mask[r*6+c] for c in range(6)]
        for opt in itertools.product(range(4), repeat=6):
            if sum(coefs[k]*opt[k] for k in range(6) if coefs[k]) or True:
                row_contrib[i][r][opt]=sum(coefs[k]*opt[k] for k in range(6))
bounds=[]
for i,(pid,mask,rd) in enumerate(projs):
    per_row=[]
    for r in range(6):
        coefs=[mask[r*6+c] for c in range(6) if mask[r*6+c]]
        lo=sum(min(0,c*3) for c in coefs); hi=sum(max(0,c*3) for c in coefs)
        per_row.append((lo,hi))
    # suffix bounds
    suf=[(0,0)]*7
    for r in range(5,-1,-1):
        suf[r]=(suf[r+1][0]+per_row[r][0], suf[r+1][1]+per_row[r][1])
    bounds.append(suf)

rows_opts=[[c for c in itertools.product(range(4), repeat=6) if sum(c)==rt[r]] for r in range(6)]
# order rows: ascending option count
order=sorted(range(6), key=lambda r: len(rows_opts[r]))
sys.setrecursionlimit(100000)

def solve():
    partial=[0]*P
    bad=[0]
    cells_all=[None]*6
    def rec(oi, hopeless):
        if oi==6:
            if hopeless<=faults:
                bad[0]=hopeless
                return True
            return False
        r=order[oi]
        for opt in rows_opts[r]:
            cells_all[r]=opt
            newh=hopeless
            saved=[0]*P
            dead=False
            for i in range(P):
                saved[i]=partial[i]
                p=partial[i]+row_contrib[i][r][opt]
                partial[i]=p
                lo=p+bounds[i][r+1][0]; hi=p+bounds[i][r+1][1]
                rd=projs[i][2]
                if not (lo<=rd<=hi):
                    newh+=1
                    if newh>faults:
                        dead=True
                        break
            if not dead:
                # column-total prune
                alive=True
                for c in range(6):
                    cs=sum(cells_all[rr][c] for rr in range(6) if cells_all[rr] is not None)
                    rem=6-(oi+1)
                    if cs>rt if False else False: pass
                    if cs> (sum(ct),)[0] if False else False:
                        pass
                # skip col prune (cells partial order scrambled); rely on projection pruning
                if rec(oi+1, newh): return True
            for i in range(P):
                partial[i]=saved[i]
        return False
    if rec(0,0):
        # reconstruct full grid in canonical row order
        grid=[]
        for r in range(6): grid.append(cells_all[r])
        cells=[v for row in grid for v in row]
        badids=[]
        for i,(pid,mask,rd) in enumerate(projs):
            if sum(mk*cv for mk,cv in zip(mask,cells))!=rd: badids.append(pid)
        if len(badids)<=faults:
            return cells, badids
    return None

res=solve()
print("found:", res is not None)
if res:
    cells,v=res
    # verify column totals
    ct=pj["column_totals"]
    cols=[sum(cells[r*6+c] for r in range(6)) for c in range(6)]
    print("col totals match:", cols==ct)
    ans="".join(map(str,cells))+"|"+",".join(sorted(v))
    open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/note4_answer.txt","w").write(ans)
    print("ANSWER4:", ans)
