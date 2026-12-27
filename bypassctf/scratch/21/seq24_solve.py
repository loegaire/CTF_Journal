import sys, json, itertools, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq23_circular_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq23_bitbus_answer.txt').read().strip()
blocks=chain.get_seq(24,prev)
# ---------- Block 0: Sealed Cargo ----------
rec,files=blocks[0]; fd={n:d for n,d in files}
cargo=json.loads(fd['cargo.json'])
w=cargo['weights']; cap=cargo['capacity']; inc=cargo['incompatibilities']
n=len(w)
incset={frozenset(p) for p in inc}
print("n",n,"cap",cap,"total w",sum(w),"lower bound",-(-sum(w)//cap))
# enumerate valid containers (subsets with weight<=cap and no incompatible pair)
valid=[]
for mask in range(1,1<<n):
    items=[i for i in range(n) if mask>>i&1]
    if sum(w[i] for i in items)>cap: continue
    ok=True
    for a in range(len(items)):
        for b in range(a+1,len(items)):
            if frozenset((items[a],items[b])) in incset: ok=False; break
        if not ok: break
    if ok: valid.append(tuple(items))
print("valid containers:",len(valid))
# DFS exact cover minimizing count; among min count choose lexicographically smallest sorted list of containers
best=[None,None]  # [count, canonical]
# index valid containers by lowest item
by_low=collections.defaultdict(list)
for c in valid: by_low[c[0]].append(c)
import sys
sys.setrecursionlimit(10000)
allmask=(1<<n)-1
nodes=0
def canon(containers):
    return tuple(sorted(containers))
def dfs(rem_mask, chosen, cnt):
    global nodes
    nodes+=1
    if rem_mask==0:
        can=canon(chosen)
        if best[0] is None or cnt<best[0] or (cnt==best[0] and can<best[1]):
            best[0]=cnt; best[1]=can
        return
    if best[0] is not None and cnt>=best[0]: return
    # lower bound: remaining weight / cap
    remw=sum(w[i] for i in range(n) if rem_mask>>i&1)
    lb=(remw+cap-1)//cap
    if best[0] is not None and cnt+lb>best[0]: return
    # pick lowest-index remaining item
    i=(rem_mask & -rem_mask).bit_length()-1
    for cont in by_low[i]:
        cmask=0
        for x in cont: cmask|=1<<x
        if cmask & rem_mask == cmask:
            dfs(rem_mask^cmask, chosen+[cont], cnt+1)
dfs(allmask, [], 0)
print("nodes",nodes,"min containers",best[0])
print("canonical containers:",best[1])
ans0=str(best[0])+"|"+";".join(",".join(map(str,c)) for c in best[1])
print("ANSWER0:",ans0)
open('/home/thinh/ctf/bypassctf/scratch/21/seq24_cargo_answer.txt','w').write(ans0)
# ---------- Block 1: Twofold Inventory ----------
rec,files=blocks[1]; fd={n:d for n,d in files}
inv=json.loads(fd['inventory.json'])
items=inv['items']; tm=inv['total_mass']; tf=inv['total_flux']; cc=inv['class_counts']
print("items",len(items),"total_mass",tm,"total_flux",tf,"class_counts",cc)
byclass=collections.defaultdict(list)
for it in items: byclass[it['class']].append(it)
for k,v in byclass.items(): print("class",k,"count",len(v))
# enumerate choices per class: choose cc[k] from each class
perclass={}
for k in range(5):
    its=byclass[k]; r=cc[k]
    combos=[]
    for comb in itertools.combinations(its,r):
        combos.append((sum(x['mass'] for x in comb), sum(x['flux'] for x in comb), tuple(sorted(x['id'] for x in comb))))
    perclass[k]=combos
    print("class",k,"combos",len(combos))
# meet in middle: A = classes 0,1,2 ; B = classes 3,4
A={}
for a in perclass[0]:
    for b in perclass[1]:
        for c in perclass[2]:
            key=(a[0]+b[0]+c[0], a[1]+b[1]+c[1])
            ids=a[2]+b[2]+c[2]
            if key in A: print("collision A",key)
            A[key]=ids
print("A entries",len(A))
sols=[]
for d in perclass[3]:
    for e in perclass[4]:
        key=(tm-(d[0]+e[0]), tf-(d[1]+e[1]))
        if key in A:
            sols.append(tuple(sorted(A[key]+d[2]+e[2])))
print("solutions:",sols[:5],"count",len(sols))
if len(sols)==1:
    ans1=",".join(sols[0])
    print("ANSWER1:",ans1)
    open('/home/thinh/ctf/bypassctf/scratch/21/seq24_inventory_answer.txt','w').write(ans1)
else:
    print("NOT UNIQUE, refine")
