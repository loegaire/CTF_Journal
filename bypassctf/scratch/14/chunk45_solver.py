import re, json, itertools, numpy as np
from collections import Counter, defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_045.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
# ---- Hidden Dendrite ----
j0=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
leaves=j0['leaves']; reps=j0['replicates']
by=defaultdict(list)
for a,b,h in reps: by[tuple(sorted((a,b)))].append(h)
print("leaves",len(leaves),"pairs",len(by),"counts",Counter(len(v) for v in by.values()))
dist={}; stats=Counter()
for k,v in by.items():
    c=Counter(v); mode,cnt=c.most_common(1)[0]; stats[(len(v),cnt)]+=1; dist[k]=mode
print("majority stats",stats)
def D(a,b): return dist[tuple(sorted((a,b)))]
merges=[]
def build(S):
    if len(S)<=1: return
    h=max(D(S[i],S[jj]) for i in range(len(S)) for jj in range(i+1,len(S)))
    x=S[0]
    A=[y for y in S if y==x or D(x,y)<h]
    B=[y for y in S if y!=x and D(x,y)==h]
    merges.append((h,sorted(S)))
    build(A); build(B)
build(leaves)
merges.sort(key=lambda z:z[0])
print("nmerges",len(merges),"distinct heights",len(set(h for h,_ in merges))==len(merges))
dend=';'.join(f"{h}:{','.join(cl)}" for h,cl in merges)
print("dendrite answer len",len(dend))
print(dend[:300],"...")
open('dendrite45_answer.txt','w').write(dend)
# ---- Threefold Budget ----
j1=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
items=j1['items']; budgets=j1['budgets']; n=len(items)
print("nitems",n,"budgets",budgets)
def enum_half(idxs):
    m=len(idxs); out=[]
    for mask in range(1<<m):
        c0=c1=c2=v=0; sel=[]
        for k in range(m):
            if mask>>k&1:
                it=items[idxs[k]]; c0+=it['costs'][0]; c1+=it['costs'][1]; c2+=it['costs'][2]; v+=it['value']; sel.append(idxs[k])
        out.append((c0,c1,c2,v,tuple(sel)))
    return out
A=enum_half(list(range(12))); B=enum_half(list(range(12,24)))
print("half subsets",len(A),len(B))
costsA=np.array([[a[0],a[1],a[2]] for a in A],dtype=np.int32); valA=np.array([a[3] for a in A],dtype=np.int32)
tupsA=[a[4] for a in A]
best_val=-1; best_tup=None
b0,b1,b2=budgets
for cb0,cb1,cb2,vb,tb in B:
    if cb0>b0 or cb1>b1 or cb2>b2: continue
    r0=b0-cb0; r1=b1-cb1; r2=b2-cb2
    mask=(costsA[:,0]<=r0)&(costsA[:,1]<=r1)&(costsA[:,2]<=r2)
    if not mask.any(): continue
    mx=int(valA[mask].max())
    idxs=np.nonzero(mask & (valA==mx))[0]
    # choose lex smallest A tuple among max val
    bestA=None
    for ii in idxs:
        t=tupsA[ii]
        if bestA is None or t<bestA: bestA=t
    total=mx+vb
    comb=bestA+tb
    if total>best_val or (total==best_val and (best_tup is None or comb<best_tup)):
        best_val=total; best_tup=comb
print("BEST value",best_val,"selected",best_tup)
ans=f"{best_val}|"+','.join(f"B{i:02d}" for i in best_tup)
print("budget answer",ans)
open('budget45_answer.txt','w').write(ans)
# verify cost/benefit
tt=[0,0,0]; vv=0
for i in best_tup:
    for d in range(3): tt[d]+=items[i]['costs'][d]
    vv+=items[i]['value']
print("verify costs",tt,"<= budgets",budgets,"value",vv)
