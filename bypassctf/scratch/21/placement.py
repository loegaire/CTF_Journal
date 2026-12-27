import json, sys, time
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq12_placement.json'))
sites=d['sites']; dist=d['distance']; plac=d['placement']; inter=d['interaction']; n=len(sites)
allowed=[[s for s in range(n) if plac[i][s] is not None] for i in range(n)]
order=sorted(range(n), key=lambda i:len(allowed[i]))
print("order",order,"allowed counts",[len(allowed[i]) for i in order])
# greedy initial solution
def greedy(order):
    used=set(); assign={}; cost=0
    for i in order:
        best=None
        for s in allowed[i]:
            if s in used: continue
            c=plac[i][s]+sum(inter[i][j]*dist[s][assign[j]] for j in assign)
            if best is None or c<best[0]: best=(c,s)
        assign[i]=best[1]; used.add(best[1]); cost+=best[0]
    return cost,assign
best=(10**18,None)
for _ in range(1):
    c,a=greedy(order)
    if c<best[0]: best=(c,a)
print("greedy",best[0],best[1])
# Also run greedy from all orderings? fine.
best_cost=best[0]; best_assign=[best[1][i] for i in range(n)]
print("initial best cost",best_cost,"assign",best_assign)
sys.setrecursionlimit(10000)
t0=time.time(); nodes=0
assigned=[]  # list of (instr, site)
used=[False]*n
current=[None]*n
def lb(partial, k):  # lower bound from position k in order
    total=partial
    for idx in range(k,len(order)):
        i=order[idx]
        mn=None
        for s in allowed[i]:
            if used[s]: continue
            c=plac[i][s]
            for j,sj in assigned: c+=inter[i][j]*dist[s][sj]
            if mn is None or c<mn: mn=c
        if mn is None: return None
        total+=mn
    return total
def dfs(k, partial):
    global best_cost,best_assign,nodes
    nodes+=1
    if k==len(order):
        if partial<best_cost:
            best_cost=partial; best_assign=current[:]
            print("NEW BEST",best_cost,best_assign,"time",round(time.time()-t0,2),"nodes",nodes)
        return
    i=order[k]
    # candidates with incremental cost + lower bound
    cands=[]
    for s in allowed[i]:
        if used[s]: continue
        inc=plac[i][s]+sum(inter[i][j]*dist[s][sj] for j,sj in assigned)
        cands.append((inc,s))
    cands.sort()
    for inc,s in cands:
        npart=partial+inc
        used[s]=True; current[i]=s; assigned.append((i,s))
        l=lb(npart,k+1)
        if l is not None and l<best_cost:
            dfs(k+1,npart)
        assigned.pop(); used[s]=False; current[i]=None
dfs(0,0)
print("DONE best",best_cost,"assign",best_assign,"nodes",nodes,"time",time.time()-t0)
# verify cost
def total_cost(a):
    c=sum(plac[i][a[i]] for i in range(n))
    for i in range(n):
        for j in range(i+1,n):
            c+=inter[i][j]*dist[a[i]][a[j]]
    return c
print("verified cost",total_cost(best_assign))
ans=','.join(map(str,best_assign))+'|'+str(best_cost)
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq12_placement_answer.txt','w').write(ans)
