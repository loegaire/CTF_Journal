import sys, json, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq53_echoes_answer.txt').read().strip()+"\n"+open('seq53_residue_answer.txt').read().strip()
blocks=chain.get_seq(54,prev)
fd={n:d for n,d in blocks[1][1]}
net=json.loads(fd['network.json'])
sched={k:tuple(v) for k,v in json.load(open('seq54_gates.json')).items()}
nodes=net['nodes']; edges=net['edges']; ckpts=net['checkpoints']
Ebudget=net['energy']; Rbudget=net['risk']; deadline=net['deadline']
pcolor=net['permit_color']; disc=net['permit_discount']; cfee=net['change_fee']
N=len(nodes); nidx={n:i for i,n in enumerate(nodes)}
print("nodes",nodes)
print("ckpts",ckpts,"E",Ebudget,"R",Rbudget,"deadline",deadline,"pcolor",pcolor,"disc",disc,"cfee",cfee)
adj=collections.defaultdict(list)
for e in edges:
    eid,o,d,toll,dur,en,risk,col,g= e
    assert g in sched, g
    p,a,s=sched[g]
    adj[nidx[o]].append((eid,nidx[d],toll,dur,en,risk,col,p,a,s,g))
START=nidx[nodes[0]]; END=nidx[nodes[-1]]; ck0=nidx[ckpts[0]]; ck1=nidx[ckpts[1]]
print("START",START,nodes[START],"END",END,nodes[END],"ck0",ck0,ckpts[0],"ck1",ck1,ckpts[1])
def earliest(t,p,a,s):
    r=(t-a)%p
    return t if r<s else t+(p-r)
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
        node,en,risk,mask,prev_col,col_stage,vouch=state
        for (eid,dst,toll,dur,e_en,e_risk,col,p,a,s,g) in adj[node]:
            nen=en+e_en; nrisk=risk+e_risk
            if nen>Ebudget or nrisk>Rbudget: continue
            depart=earliest(t,p,a,s); arr=depart+dur
            if arr>deadline: continue
            fee=cfee if (prev_col!=4 and prev_col!=col) else 0
            base=toll+fee; nmask=mask|(1<<col)
            nstage,nvouch=norm_stage(dst,col_stage,vouch)
            opts=[(base,nvouch)]
            if vouch==1 and col==pcolor: opts.append((max(0,toll-disc)+fee,2))
            for addc,nv in opts:
                ns=(dst,nen,nrisk,nmask,col,nstage,nv)
                nc=cost+addc
                old=dp[arr].get(ns)
                if old is None or nc<old: dp[arr][ns]=nc
print("total states",sum(len(d) for d in dp))
# find min toll over all goal states, then min arrival
CST=None
for t in range(deadline+1):
    for state,cost in dp[t].items():
        node,en,risk,mask,prev_col,st,v=state
        if node==END and st==2 and v==2 and mask==15:
            if CST is None or cost<CST: CST=cost
print("min toll",CST)
ARR=None
for t in range(deadline+1):
    for state,cost in dp[t].items():
        node,en,risk,mask,prev_col,st,v=state
        if node==END and st==2 and v==2 and mask==15 and cost==CST:
            if ARR is None or t<ARR: ARR=t
print("min arrival at min toll",ARR)
# backward g to ARR
g=[dict() for _ in range(ARR+1)]
for state,cost in dp[ARR].items():
    node,en,risk,mask,prev_col,st,v=state
    if node==END and st==2 and v==2 and mask==15 and cost==CST:
        g[ARR][state]=0
for t in range(ARR-1,-1,-1):
    for state in dp[t]:
        node,en,risk,mask,prev_col,col_stage,vouch=state
        bestg=INF
        for (eid,dst,toll,dur,e_en,e_risk,col,p,a,s,gtag) in adj[node]:
            nen=en+e_en; nrisk=risk+e_risk
            if nen>Ebudget or nrisk>Rbudget: continue
            depart=earliest(t,p,a,s); arr=depart+dur
            if arr>ARR: continue
            fee=cfee if (prev_col!=4 and prev_col!=col) else 0
            base=toll+fee; nmask=mask|(1<<col)
            nstage,nvouch=norm_stage(dst,col_stage,vouch)
            opts=[(base,nvouch)]
            if vouch==1 and col==pcolor: opts.append((max(0,toll-disc)+fee,2))
            for addc,nv in opts:
                ns=(dst,nen,nrisk,nmask,col,nstage,nv)
                vv=g[arr].get(ns)
                if vv is not None and addc+vv<bestg: bestg=addc+vv
        if bestg<INF: g[t][state]=bestg
print("g[0] start:",g[0].get((START,0,0,0,4,0,0)))
sols=[]
def rec(t,state,cost_used,seq,voucher_eid):
    if t==ARR:
        node,en,risk,mask,prev_col,st,v=state
        if node==END and st==2 and v==2 and mask==15 and cost_used==CST:
            sols.append((tuple(seq),voucher_eid))
        return
    node,en,risk,mask,prev_col,col_stage,vouch=state
    for (eid,dst,toll,dur,e_en,e_risk,col,p,a,s,gtag) in adj[node]:
        nen=en+e_en; nrisk=risk+e_risk
        if nen>Ebudget or nrisk>Rbudget: continue
        depart=earliest(t,p,a,s); arr=depart+dur
        if arr>ARR: continue
        fee=cfee if (prev_col!=4 and prev_col!=col) else 0
        base=toll+fee; nmask=mask|(1<<col)
        nstage,nvouch=norm_stage(dst,col_stage,vouch)
        opts=[(base,nvouch,None)]
        if vouch==1 and col==pcolor: opts.append((max(0,toll-disc)+fee,2,eid))
        for addc,nv,usedeid in opts:
            ns=(dst,nen,nrisk,nmask,col,nstage,nv)
            vv=g[arr].get(ns)
            if vv is None: continue
            if cost_used+addc+vv!=CST: continue
            rec(arr,ns,cost_used+addc,seq+[dst], usedeid if usedeid is not None else voucher_eid)
rec(0,(START,0,0,0,4,0,0),0,[START],None)
print("num optimal paths:",len(sols))
sols=sorted(set(sols),key=lambda x:(x[0], x[1] if x[1] is not None else ''))
for s in sols[:10]:
    print("  seq",[nodes[i] for i in s[0]],"voucher",s[1])
bestseq,voucher_eid=sols[0]
node_str=">".join(nodes[i] for i in bestseq)
gs=";".join(f"{tag}:{sched[tag][0]},{sched[tag][1]},{sched[tag][2]}" for tag in sorted(sched))
ans=f"{gs}|{node_str}|{voucher_eid}|{CST}|{ARR}"
print("ANSWER:",ans)
open('seq54_timetable_answer.txt','w').write(ans+"\n")
