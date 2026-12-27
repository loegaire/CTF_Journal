import re, json, itertools
html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_032.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
V=j['vertices']; LS=j['left_size']; edges=j['edges']; quotas=j['quotas']
print("V",V,"left_size",LS,"nedges",len(edges),"nquotas",len(quotas))
for q in quotas: print("quota",q['vertices'],"left_count",q['left_count'])
print("edges sample",edges[:5])
# verify quota sizes
print("quota sizes",[len(q['vertices']) for q in quotas])
qmasks=[(sum(1<<v for v in q['vertices']), q['left_count']) for q in quotas]
# enumeration
mincost=None; bestvec=None; nvalid=0
others=range(1,V)
for comb in itertools.combinations(others, LS-1):
    mask=1  # vertex 0
    for v in comb: mask |= 1<<v
    ok=True
    for qm,lc in qmasks:
        if (mask & qm).bit_count()!=lc: ok=False; break
    if not ok: continue
    nvalid+=1
    cost=0
    for u,v,w in edges:
        if ((mask>>u)&1)!=((mask>>v)&1): cost+=w
    vec=(0,)+comb
    if mincost is None or cost<mincost or (cost==mincost and vec<bestvec):
        mincost=cost; bestvec=vec
print("valid subsets",nvalid,"mincost",mincost,"bestvec",bestvec)
ans=f"{mincost}|"+','.join(map(str,bestvec))
print("ANSWER",ans)
open('severance_answer.txt','w').write(ans)
