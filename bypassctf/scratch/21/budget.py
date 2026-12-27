import json, itertools
import numpy as np
data=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq3_budgets.json'))
items=data['items']; budgets=data['budgets']
print("items",len(items),"budgets",budgets)
ids=[it['id'] for it in items]
assert ids==sorted(ids)
def half_arrays(items):
    n=len(items); m=1<<n
    idx=np.arange(m)
    c1=np.zeros(m,np.int32); c2=np.zeros(m,np.int32); c3=np.zeros(m,np.int32); val=np.zeros(m,np.int32)
    for k,it in enumerate(items):
        bit=((idx>>k)&1).astype(np.int32)
        c1+=bit*it['costs'][0]; c2+=bit*it['costs'][1]; c3+=bit*it['costs'][2]; val+=bit*it['value']
    return c1,c2,c3,val
L=items[:12]; R=items[12:]
Lc=half_arrays(L); Rc=half_arrays(R)
B0,B1,B2=budgets
# find max value
best=-1
for s in range(0,4096,256):
    e=min(s+256,4096)
    tc1=Lc[0][s:e,None]+Rc[0][None,:]
    tc2=Lc[1][s:e,None]+Rc[1][None,:]
    tc3=Lc[2][s:e,None]+Rc[2][None,:]
    feas=(tc1<=B0)&(tc2<=B1)&(tc3<=B2)
    v=np.where(feas, Lc[3][s:e,None]+Rc[3][None,:], -1)
    mv=int(v.max())
    if mv>best: best=mv
print("best value",best)
# collect optimal pairs and find lexicographically min tuple
def bits_to_ids(mask, base):
    return tuple(items[base+k]['id'] for k in range(12) if (mask>>k)&1)
besttuple=None; bestpairs=[]
for s in range(0,4096,256):
    e=min(s+256,4096)
    tc1=Lc[0][s:e,None]+Rc[0][None,:]
    tc2=Lc[1][s:e,None]+Rc[1][None,:]
    tc3=Lc[2][s:e,None]+Rc[2][None,:]
    feas=(tc1<=B0)&(tc2<=B1)&(tc3<=B2)
    v=np.where(feas, Lc[3][s:e,None]+Rc[3][None,:], -1)
    ys,xs=np.where(v==best)
    for li,rj in zip(ys,xs):
        i=s+int(li); j=int(rj)
        t=bits_to_ids(i,0)+bits_to_ids(j,12)
        if besttuple is None or t<besttuple:
            besttuple=t; bestpairs=[(i,j)]
        elif t==besttuple:
            bestpairs.append((i,j))
print("num lexicographically-min optimal subsets:",len(bestpairs))
print("best tuple:",besttuple)
# build answer
sel=','.join(besttuple)
ans=f"{best}|{sel}"
print("ANSWER:",ans)
# verify
i,j=bestpairs[0]
c=[0,0,0]; v=0; chosen=[]
for k in range(12):
    if (i>>k)&1: chosen.append(items[k]); 
for k in range(12):
    if (j>>k)&1: chosen.append(items[12+k]);
for it in chosen:
    for d in range(3): c[d]+=it['costs'][d]
    v+=it['value']
print("verify costs",c,"<= budgets",budgets, [c[d]<=budgets[d] for d in range(3)], "value",v)
open('/home/thinh/ctf/bypassctf/scratch/21/seq3_budget_answer.txt','w').write(ans)
