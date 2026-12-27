import json
from functools import lru_cache
j=json.load(open('rec13_art1_0_cargo.json'))
W=j['weights']; cap=j['capacity']; inc=j['incompatibilities']
N=len(W)
print("N",N,"sum",sum(W),"cap",cap,"lb",-(-sum(W)//cap))
incmask=[0]*N
for a,b in inc:
    incmask[a]|=1<<b; incmask[b]|=1<<a
full=(1<<N)-1
wt=[0]*(1<<N); bad=[False]*(1<<N)
for mask in range(1,1<<N):
    lb=mask & -mask; i=lb.bit_length()-1
    pm=mask^lb
    wt[mask]=wt[pm]+W[i]
    bad[mask]=bad[pm] or bool(incmask[i]&pm)
feas=[False]*(1<<N)
for mask in range(1,1<<N):
    feas[mask]=(wt[mask]<=cap and not bad[mask])
print("feasible subsets:",sum(feas))
INF=99
f=[INF]*(1<<N); f[0]=0
# f[mask]: min bins; iterate submasks containing lowest bit
for mask in range(1,1<<N):
    lb=mask&-mask
    sub=mask
    best=INF
    # enumerate submasks of mask containing lb
    rest=mask^lb
    s=rest
    while True:
        S=s|lb
        if feas[S]:
            v=1+f[mask^S]
            if v<best: best=v
        if s==0: break
        s=(s-1)&rest
    f[mask]=best
print("min bins",f[full])
# count optimal partitions canonical by lowest bit
@lru_cache(None)
def cnt(mask):
    if mask==0: return 1
    lb=mask&-mask; rest=mask^lb
    tot=0; s=rest
    while True:
        S=s|lb
        if feas[S] and f[mask^S]==f[mask]-1:
            tot+=cnt(mask^S)
        if s==0: break
        s=(s-1)&rest
    return tot
print("number of optimal partitions:", cnt(full))

# enumerate all optimal partitions, canonical by lowest bit
best_vec=None; best_parts=0
blocks=[]
def enum(mask):
    global best_vec,best_parts
    if mask==0:
        vec=tuple(sorted(tuple(blocks)))
        if best_vec is None or vec<best_vec:
            best_vec=vec; best_parts=1
        elif vec==best_vec:
            best_parts+=1
        return
    lb=mask&-mask; rest=mask^lb
    s=rest
    while True:
        S=s|lb
        if feas[S] and f[mask^S]==f[mask]-1:
            blocks.append([i for i in range(N) if S>>i&1])
            enum(mask^S)
            blocks.pop()
        if s==0: break
        s=(s-1)&rest
enum(full)
print("best vector:",best_vec,"ties",best_parts)
ans=str(f[full])+"|"+";".join(",".join(map(str,b)) for b in best_vec)
print("ANSWER:",ans)
open('p27_cargo_ans.txt','w').write(ans)
# verify
for b in best_vec: print(" bin",b,"weight",sum(W[i] for i in b),"incompat-free",all(not (incmask[i]>>k&1) for i in b for k in b if i!=k))
