import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq24_cargo_answer.txt').read().strip()+"\n"+open('seq24_inventory_answer.txt').read().strip()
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
            L.append((a,b,cost,tuple(eq),(1<<a)|(1<<b)))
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
        r=mincost(c+1, mask|m); v=cost+r
        if v<best: best=v
    return best
TARGET=11916
def conflicts(eq, chosen):
    return any(s<f2 and s2<f for s,f in eq for s2,f2 in chosen)
sols=[]
def dfs(c, mask, cost, eqall, vec):
    lb=mincost(c, mask)
    if lb>=INF or cost+lb>TARGET: return
    if c==NC:
        if mask==full and cost==TARGET: sols.append(tuple(vec))
        return
    for a,b,oc,eq,m in opts[c]:
        if m & mask: continue
        if conflicts(eq, eqall): continue
        dfs(c+1, mask|m, cost+oc, eqall+list(eq), vec+[(a,b)])
dfs(0,0,0,[],[])
print("number of optimal valid solutions:",len(sols))
print("lexicographically smallest:",min(sols))
print("all equal?", all(s==sols[0] for s in sols))
