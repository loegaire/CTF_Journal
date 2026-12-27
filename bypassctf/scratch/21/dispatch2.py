import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq24_cargo_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq24_inventory_answer.txt').read().strip()
blocks=chain.get_seq(25,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
sch=json.loads(fd['schedule.json'])
jobs=sch['jobs']; crews=sch['crews']; fees=sch['fees']; itrav=sch['initial_travel']; tt=sch['transfer_time']; tf=sch['transfer_fee']; tc=sch['travel_charge']
NJ=len(jobs); NC=len(crews)
def schedule(c,a,b):
    cc=crews[c]['ready']; fa=fees[c][a]; fb=fees[c][b]
    if fa is None or fb is None: return None
    sa=max(jobs[a]['earliest'], cc+itrav[c][a]); fia=sa+jobs[a]['duration']
    if fia>jobs[a]['latest_finish']: return None
    sb=max(jobs[b]['earliest'], fia+tt[a][b]); fib=sb+jobs[b]['duration']
    if fib>jobs[b]['latest_finish']: return None
    cost=fa+fb+tf[a][b]+itrav[c][a]*tc
    return (sa,fia,sb,fib,cost)
opts=[]
for c in range(NC):
    L=[]
    for a in range(NJ):
        for b in range(NJ):
            if a==b: continue
            r=schedule(c,a,b)
            if r is None: continue
            sa,fia,sb,fib,cost=r
            eq=[]
            if jobs[a]['equipment']: eq.append((sa,fia))
            if jobs[b]['equipment']: eq.append((sb,fib))
            L.append((a,b,cost,tuple(eq), (1<<a)|(1<<b)))
    opts.append(L)
from functools import lru_cache
INF=10**18
full=(1<<NJ)-1
@lru_cache(maxsize=None)
def mincost(c, mask):
    if c==NC: return 0 if mask==full else INF
    best=INF
    for a,b,cost,eq,m in opts[c]:
        if m & mask: continue
        r=mincost(c+1, mask|m)
        v=cost+r
        if v<best: best=v
    return best
print("unconstrained lb:",mincost(0,0))
# DFS branch and bound
best=[INF,None]
nodes=[0]
def conflicts(eqlist, chosen_eq):
    for (s,f) in eqlist:
        for (s2,f2) in chosen_eq:
            if s<f2 and s2<f: return True
    return False
def dfs(c, mask, cost, eqall, vec):
    nodes[0]+=1
    lb=mincost(c, mask)
    if lb>=INF or cost+lb>best[0]: return
    if c==NC:
        if mask==full and cost<best[0]:
            best[0]=cost; best[1]=vec[:]
        return
    # sort opts by cost for quick good solutions
    for a,b,oc,eq,m in opts[c]:
        if m & mask: continue
        if conflicts(eq, eqall): continue
        dfs(c+1, mask|m, cost+oc, eqall+list(eq), vec+[(a,b)])
dfs(0,0,0,[],[])
print("B&B best cost:",best[0],"vec:",best[1],"nodes",nodes[0])
# Now find lexicographically smallest among best cost: DFS in lexicographic order (a,b)
# sort opts per crew by (a,b)
opts_lex=[sorted(o, key=lambda o:(o[0],o[1])) for o in opts]
found=[None]
def dfs_lex(c, mask, cost, eqall, vec):
    if cost>best[0]: return
    lb=mincost(c, mask)
    if lb>=INF or cost+lb>best[0]: return
    if found[0] is not None: return
    if c==NC:
        if mask==full and cost==best[0]: found[0]=vec[:]
        return
    for a,b,oc,eq,m in opts_lex[c]:
        if m & mask: continue
        if conflicts(eq, eqall): continue
        dfs_lex(c+1, mask|m, cost+oc, eqall+list(eq), vec+[(a,b)])
        if found[0] is not None: return
dfs_lex(0,0,0,[],[])
print("lex-smallest optimal:",found[0])
vec=found[0]
# build answer string: C00:Jxx>Jyy|...|total-cost
parts=[]
for c,(a,b) in enumerate(vec):
    parts.append(f"{crews[c]['id']}:{jobs[a]['id']}>{jobs[b]['id']}")
ans="|".join(parts)+"|"+str(best[0])
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq25_dispatch_answer.txt','w').write(ans)
# full verification of the chosen vector
eqall=[]
for c,(a,b) in enumerate(vec):
    sa,fia,sb,fib,cost=schedule(c,a,b)
    print(crews[c]['id'],jobs[a]['id'],jobs[b]['id'],"startA",sa,"finA",fia,"startB",sb,"finB",fib,"cost",cost, "eqA",jobs[a]['equipment'],"eqB",jobs[b]['equipment'])
    if jobs[a]['equipment']: eqall.append((sa,fia,c))
    if jobs[b]['equipment']: eqall.append((sb,fib,c))
print("equipment intervals:",eqall)
for i in range(len(eqall)):
    for j in range(i+1,len(eqall)):
        a1,b1,c1=eqall[i]; a2,b2,c2=eqall[j]
        if c1!=c2 and a1<b2 and a2<b1: print("OVERLAP!",eqall[i],eqall[j])
