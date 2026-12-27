import re, json, time
from collections import defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_033.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js0=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={it['name']:it['json'] for it in js0}
net=d['network.json']; ge=d['gate-experiments.json']
pr=ge['period_range']
# schedules
sched={}
for g in ge['gates']:
    best=None
    for p in range(pr[0],pr[1]+1):
        for a in range(p):
            for s in range(1,p):
                mism=sum(1 for t,legal in g['observations'] if ((((t-a)%p)<s) != bool(legal)))
                if best is None or mism<best[0]: best=(mism,p,a,s)
    sched[g['gate']]=(best[1],best[2],best[3])
print("schedules",sched)
nodes=net['nodes']; N=len(nodes); idx={nm:i for i,nm in enumerate(nodes)}
E=[]
for e in net['edges']:
    eid,u,v,toll,dur,en,risk,color,gate=e
    p,a,s=S=g=sched[gate]
    E.append((idx[u],idx[v],toll,dur,en,risk,color,(p,a,s),eid))
adj=[[] for _ in range(N)]
for ei,e in enumerate(E): adj[e[0]].append(ei)
start=idx[nodes[0]]; end=idx[nodes[-1]]; cp1=idx[net['checkpoints'][0]]; cp2=idx[net['checkpoints'][1]]
energy_b=net['energy']; risk_b=net['risk']; deadline=net['deadline']; permit=net['permit_color']; disc=net['permit_discount']; cfee=net['change_fee']
print("start",start,"end",end,"cp",cp1,cp2,"budgets",energy_b,risk_b,deadline,"permit",permit,disc,"cfee",cfee)
# state key: (node,mask,stage,vused,prev_color,energy,risk)
dp=[dict() for _ in range(deadline+1)]
init_key=(start,0,0,0,4,0,0)
dp[0][init_key]=(0,(start,),'')
t0=time.time()
best=None
for t in range(deadline+1):
    bucket=dp[t]
    if not bucket: continue
    if t%10==0: print("t",t,"states",len(bucket),"elapsed",round(time.time()-t0,1))
    for (u,mask,stage,vused,prev,en,risk),(cost,path,vid) in bucket.items():
        if u==end and mask==15 and stage==2 and vused==1:
            cand=(cost,t,path,vid)
            if best is None or cand<best:
                best=cand
        for ei in adj[u]:
            uu,v,toll,dur,en_e,risk_e,color,(p,a,s),eid=E[ei]
            # earliest departure
            r=(t-a)%p
            dep=t if r<s else t+(p-r)
            t2=dep+dur
            if t2>deadline: continue
            en2=en+en_e
            if en2>energy_b: continue
            risk2=risk+risk_e
            if risk2>risk_b: continue
            # stage update
            st2=stage
            if stage==0 and v==cp1: st2=1
            elif stage==1 and v==cp2: st2=2
            # change fee
            add_change=0 if prev==4 else (cfee if color!=prev else 0)
            nmask=mask | (1<<color)
            # branch voucher
            branches=[]
            if vused==0 and stage>=1 and color==permit:
                # use voucher
                branches.append((1, max(0,toll-disc)+add_change, eid))
            branches.append((vused, toll+add_change, vid))
            for vused2,add,vid2 in branches:
                ncost=cost+add
                npath=path+(v,)
                key=(v,nmask,st2,vused2,color,en2,risk2)
                cur=dp[t2].get(key)
                if cur is None or (ncost,npath,vid2)<cur:
                    dp[t2][key]=(ncost,npath,vid2)
    dp[t].clear()
# final recorded during scan
print("elapsed",time.time()-t0)
print("BEST",best)
if best:
    cost,t,path,vid=best
    names='>'.join(nodes[i] for i in path)
    print("route",names)
    print("cost",cost,"arrival",t,"voucher",vid)
    print("ans", names+"|"+vid+"|"+str(cost)+"|"+str(t))
    open('route1_result.txt','w').write(f"{names}|{vid}|{cost}|{t}")
