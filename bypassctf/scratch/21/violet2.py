import sys, json, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq47_plates_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq47_projective_answer.txt').read().strip()
blocks=chain.get_seq(48,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
net=json.loads(fd['network.json'])
nodes=net['nodes']; edges=net['edges']; ckpts=net['checkpoints']
Ebudget=net['energy']; Rbudget=net['risk']; deadline=net['deadline']
pcolor=net['permit_color']; disc=net['permit_discount']; cfee=net['change_fee']
N=len(nodes); nidx={n:i for i,n in enumerate(nodes)}
adj=collections.defaultdict(list)
for e in edges:
    eid,o,d,toll,dur,en,risk,col,period,phase,span=e
    adj[nidx[o]].append((eid,nidx[d],toll,dur,en,risk,col,period,phase,span))
START=nidx['N00']; END=nidx['N48']; ck0=nidx[ckpts[0]]; ck1=nidx[ckpts[1]]
print("START",START,"END",END,"ck0",ck0,ckpts[0],"ck1",ck1,ckpts[1])
def earliest(t,period,phase,span):
    r=(t-phase)%period
    return t if r<span else t+(period-r)
def norm_stage(dst,stage,vouch):
    if dst==ck0 and stage==0:
        stage=1
        if vouch==0: vouch=1
    elif dst==ck1 and stage==1:
        stage=2
    return stage,vouch
INF=10**9
dp=[dict() for _ in range(deadline+1)]
dp[0][(START,0,0,0,4,0,0)]=0
for t in range(deadline+1):
    for state,cost in list(dp[t].items()):
        node,en,risk,mask,prev,col_stage,vouch=state
        for (eid,dst,toll,dur,e_en,e_risk,col,period,phase,span) in adj[node]:
            nen=en+e_en; nrisk=risk+e_risk
            if nen>Ebudget or nrisk>Rbudget: continue
            depart=earliest(t,period,phase,span)
            arr=depart+dur
            if arr>deadline: continue
            fee=cfee if (prev!=4 and prev!=col) else 0
            base=toll+fee
            nmask=mask|(1<<col)
            nstage,nvouch=norm_stage(dst,col_stage,vouch)
            for addc,nv in [(base,nvouch)] + ([(max(0,toll-disc)+fee,2)] if (vouch==1 and col==pcolor) else []):
                ns=(dst,nen,nrisk,nmask,col,nstage,nv)
                nc=cost+addc
                old=dp[arr].get(ns)
                if old is None or nc<old: dp[arr][ns]=nc
print("total states",sum(len(d) for d in dp))
best=None
for t in range(deadline+1):
    for state,cost in dp[t].items():
        node,en,risk,mask,prev,st,v=state
        if node==END and st==2 and v==2 and mask==15:
            if best is None or cost<best[0] or (cost==best[0] and t<best[1]): best=(cost,t,state)
print("best:",best)
CST,ARR,finstate=best
# backward DP: g[t][state] = min additional cost to reach END at exactly ARR with goal state
g=[dict() for _ in range(ARR+1)]
for state,cost in dp[ARR].items():
    node,en,risk,mask,prev,st,v=state
    if node==END and st==2 and v==2 and mask==15:
        g[ARR][state]=0
for t in range(ARR-1,-1,-1):
    for state in dp[t]:
        node,en,risk,mask,prev,col_stage,vouch=state
        bestg=INF
        for (eid,dst,toll,dur,e_en,e_risk,col,period,phase,span) in adj[node]:
            nen=en+e_en; nrisk=risk+e_risk
            if nen>Ebudget or nrisk>Rbudget: continue
            depart=earliest(t,period,phase,span); arr=depart+dur
            if arr>ARR: continue
            fee=cfee if (prev!=4 and prev!=col) else 0
            base=toll+fee; nmask=mask|(1<<col)
            nstage,nvouch=norm_stage(dst,col_stage,vouch)
            for addc,nv in [(base,nvouch)] + ([(max(0,toll-disc)+fee,2)] if (vouch==1 and col==pcolor) else []):
                ns=(dst,nen,nrisk,nmask,col,nstage,nv)
                vv=g[arr].get(ns)
                if vv is not None and addc+vv<bestg: bestg=addc+vv
        if bestg<INF: g[t][state]=bestg
print("g[0] start:",g[0].get((START,0,0,0,4,0,0)))
# enumerate optimal paths
sols=[]
def rec(t,state,cost_used,seq,vid):
    if t==ARR:
        node,en,risk,mask,prev,st,v=state
        if node==END and st==2 and v==2 and mask==15 and cost_used==CST:
            sols.append((tuple(seq),vid))
        return
    node,en,risk,mask,prev,col_stage,vouch=state
    for (eid,dst,toll,dur,e_en,e_risk,col,period,phase,span) in adj[node]:
        nen=en+e_en; nrisk=risk+e_risk
        if nen>Ebudget or nrisk>Rbudget: continue
        depart=earliest(t,period,phase,span); arr=depart+dur
        if arr>ARR: continue
        fee=cfee if (prev!=4 and prev!=col) else 0
        base=toll+fee; nmask=mask|(1<<col)
        nstage,nvouch=norm_stage(dst,col_stage,vouch)
        opts=[(base,nvouch,None)]
        if vouch==1 and col==pcolor: opts.append((max(0,toll-disc)+fee,2,eid))
        for addc,nv,usedeid in opts:
            ns=(dst,nen,nrisk,nmask,col,nstage,nv)
            vv=g[arr].get(ns)
            if vv is None: continue
            if cost_used+addc+vv!=CST: continue
            rec(arr,ns,cost_used+addc,seq+[dst], usedeid if usedeid is not None else vid)
rec(0,(START,0,0,0,4,0,0),0,[START],None)
print("num optimal paths:",len(sols))
if sols:
    sols.sort(key=lambda x:(x[0], x[1] if x[1] is not None else ''))
    seq,vid=sols[0]
    print("best seq:",seq,"voucher edge:",vid)
    node_str=">".join(nodes[i] for i in seq)
    ans=f"{node_str}|{vid}|{CST}|{ARR}"
    print("ANSWER:",ans)
    open('/home/thinh/ctf/bypassctf/scratch/21/seq48_violet_answer.txt','w').write(ans)
