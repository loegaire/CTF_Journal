import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, itertools
from chainlib import parse_record
plain=open('chunk6_plain.bin','rb').read()
title,arts=parse_record(6,plain)
obs=arts[1]['obs'][0]['json']
V=obs['vertices']; LS=obs['left_size']; edges=obs['edges']; quotas=obs['quotas']
print("V",V,"left_size",LS,"edges",len(edges),"quotas",len(quotas))
qmasks=[]
for q in quotas:
    m=0
    for v in q['vertices']: m|=1<<v
    qmasks.append((m,q['left_count']))
E=[((1<<u)|(1<<v), w, u, v) for u,v,w in edges]
# precompute weighted adjacency? just compute cut per mask
best_cut=None; best_left=None; n=0
allmask=(1<<V)-1
for comb in itertools.combinations(range(1,V), LS-1):
    m=1  # vertex 0
    for v in comb: m|=1<<v
    ok=True
    for qm,qc in qmasks:
        if (m & qm).bit_count()!=qc: ok=False; break
    if not ok: continue
    n+=1
    cut=0
    for em,w,u,v in E:
        if (m & em) in (1<<u, 1<<v): cut+=w
    if best_cut is None or cut<best_cut:
        best_cut=cut; best_left=(0,)+comb
print("checked quota-valid subsets:", n)
print("best cut", best_cut, "left", best_left)
ans=f"{best_cut}|"+",".join(map(str,best_left))
print(ans)
open('p11_severance_ans.txt','w').write(ans)
