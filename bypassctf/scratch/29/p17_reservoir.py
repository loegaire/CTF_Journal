import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json
from collections import defaultdict, deque
from chainlib import parse_record
plain=open('chunk9_plain.bin','rb').read()
title,arts=parse_record(9,plain)
j=arts[1]['obs'][0]['json']
N=j['nodes']; edges=j['edges']; demand=j['demand']
print("N",N,"edges",len(edges),"demand",demand)
# build residual graph
# each edge: forward arc (u->v, cap, cost, eid), backward arc (v->u, 0, -cost, eid)
graph=[[] for _ in range(N)]
arcs=[]
for eid,u,v,cap,cost in edges:
    f=len(arcs); r=f+1
    arcs.append([v, cap, cost, eid, r, f])  # to, cap, cost, eid, rev index, id
    arcs.append([u, 0, -cost, eid, f, r])
    graph[u].append(f); graph[v].append(r)
def spfa(s,t):
    INF=float('inf')
    dist=[INF]*N; inq=[False]*N; prev=[-1]*N
    dist[s]=0; dq=deque([s]); inq[s]=True
    while dq:
        u=dq.popleft(); inq[u]=False
        for ai in graph[u]:
            if arcs[ai][1]<=0: continue
            v=arcs[ai][0]; nd=dist[u]+arcs[ai][2]
            if nd<dist[v]:
                dist[v]=nd; prev[v]=ai
                if not inq[v]: dq.append(v); inq[v]=True
    if dist[t]==INF: return None,None
    return dist[t], prev
flow=0; total=0
while flow<demand:
    d,prev=spfa(0,N-1)
    if d is None: print("no path, flow",flow); break
    # augment 1 unit (or bottleneck)
    aug=demand-flow; v=N-1
    while v!=0:
        ai=prev[v]; aug=min(aug, arcs[ai][1]); v=arcs[arcs[ai][4]][0]
    v=N-1
    while v!=0:
        ai=prev[v]; arcs[ai][1]-=aug; arcs[arcs[ai][4]][1]+=aug; v=arcs[arcs[ai][4]][0]
    flow+=aug; total+=aug*d
    print("augment",aug,"path cost",d,"flow",flow,"total",total)
print("flow",flow,"total cost",total)
# collect edge flows
eflow=defaultdict(int)
for i in range(0,len(arcs),2):
    fwd=arcs[i]; rev=arcs[i+1]
    used=rev[1]  # reverse arc capacity equals flow sent
    if used>0: eflow[fwd[3]]+=used
parts=[f"{eid}:{amt}" for eid,amt in sorted(eflow.items())]
ans=str(total)+"|"+",".join(parts)
print("ANSWER:", ans)
open('p17_reservoir_ans.txt','w').write(ans)
# verify flow conservation
bal=[0]*N
for eid,u,v,cap,cost in edges:
    f=eflow.get(eid,0)
    bal[u]-=f; bal[v]+=f
print("balance:", bal[:5], "mid all zero:", all(b==0 for b in bal[1:-1]), "source", bal[0], "sink", bal[-1])
print("cap ok:", all(eflow.get(eid,0)<=cap for eid,u,v,cap,cost in edges))
