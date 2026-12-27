import json, itertools, numpy as np
p=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq17_partition.json'))
n=p['vertices']; k=p['left_size']; edges=p['edges']; quotas=p['quotas']
print("vertices",n,"left_size",k,"edges",len(edges),"quotas",quotas)
assert max(max(u,v) for u,v,w in edges) < n
rem=list(range(1,n))  # vertex 0 fixed left
combos=list(itertools.combinations(rem, k-1))
print("num combos",len(combos))
# build L bool (N,22)
N=len(combos)
L=np.zeros((N,n),bool)
L[:,0]=True
arr=np.array(combos,dtype=np.int8)
L[np.arange(N)[:,None], arr]=True
mask=np.ones(N,bool)
for q in quotas:
    cnt=L[:, q['vertices']].sum(axis=1)
    ok=(cnt==q['left_count'])
    print("quota",q['vertices'],q['left_count'],"pass",int(ok.sum()))
    mask &= ok
print("after quotas",int(mask.sum()))
idx=np.where(mask)[0]
cut=np.zeros(len(idx),np.int32)
LL=L[idx]
for u,v,w in edges:
    cut += w*(LL[:,u]^LL[:,v])
mn=int(cut.min())
print("min cut",mn,"count at min",int((cut==mn).sum()))
best=None
for ii in np.where(cut==mn)[0]:
    left=[0]+list(combos[idx[ii]])
    t=tuple(sorted(left))
    if best is None or t<best: best=t
print("best left vector",best)
ans=f"{mn}|"+','.join(map(str,best))
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq17_severance_answer.txt','w').write(ans)
