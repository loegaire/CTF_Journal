import re, json
html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_030.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
res=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
N=res['nodes']; edges_in=res['edges']; demand=res['demand']
s=0; t=N-1
print("N",N,"s",s,"t",t,"demand",demand,"nedges",len(edges_in))
# build edge list
# each residual edge dict: to, cap, cost, orig, dir
res_edges=[]
adj=[[] for _ in range(N)]
flow=[0]*len(edges_in)
for i,(eid,u,v,cap,cost) in enumerate(edges_in):
    fi=len(res_edges); res_edges.append({'to':v,'cap':cap,'cost':cost,'orig':i,'dir':1})
    ri=len(res_edges); res_edges.append({'to':u,'cap':0,'cost':-cost,'orig':i,'dir':-1})
    adj[u].append(fi); adj[v].append(ri)
# check edges to/from sink/source
print("edges from s",sum(1 for e in edges_in if e[1]==s),"into t",sum(1 for e in edges_in if e[2]==t))
tot=0; flow_sent=0; it=0
while flow_sent<demand:
    it+=1
    # Bellman-Ford
    INF=10**30
    dist=[INF]*N; pred=[None]*N
    dist[s]=0
    for _ in range(N-1):
        upd=False
        for u in range(N):
            if dist[u]==INF: continue
            for ei in adj[u]:
                ed=res_edges[ei]
                if ed['cap']>0 and dist[u]+ed['cost']<dist[ed['to']]:
                    dist[ed['to']]=dist[u]+ed['cost']; pred[ed['to']]=(u,ei); upd=True
        if not upd: break
    if dist[t]==INF:
        print("no path; cannot satisfy demand"); break
    # find bottleneck
    amt=demand-flow_sent; v=t; path=[]
    while v!=s:
        u,ei=pred[v]; path.append((u,ei)); amt=min(amt,res_edges[ei]['cap']); v=u
    # apply
    for u,ei in path:
        ed=res_edges[ei]; ed['cap']-=amt
        # reverse edge index: paired by construction (fi even, ri=fi+1)
        rev=ei^1
        res_edges[rev]['cap']+=amt
        flow[ed['orig']]+= ed['dir']*amt
    flow_sent+=amt; tot+=amt*dist[t]
    print("iter",it,"augment",amt,"pathlen",len(path),"pathcost",dist[t],"total",flow_sent,"cost",tot)
print("flow_sent",flow_sent,"total cost",tot)
# verify conservation and capacities
bal=[0]*N
for i,(eid,u,v,cap,cost) in enumerate(edges_in):
    f=flow[i]
    assert 0<=f<=cap, (eid,f,cap)
    bal[u]-=f; bal[v]+=f
print("source out",-bal[s],"sink in",bal[t],"others zero",all(bal[i]==0 for i in range(1,N-1)))
# compute cost independently
cost2=sum(flow[i]*edges_in[i][4] for i in range(len(edges_in)))
print("cost recompute",cost2,"match",cost2==tot)
pos=[(edges_in[i][0],flow[i]) for i in range(len(edges_in)) if flow[i]>0]
pos.sort()
ans=f"{tot}|"+','.join(f"{eid}:{f}" for eid,f in pos)
print("answer:",ans)
open('reservoir_answer.txt','w').write(ans)
