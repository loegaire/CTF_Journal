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
print("N48 out edges:",len(adj[nidx['N48']]),"N00 out:",len(adj[0]))
START=nidx['N00']; END=nidx['N48']
ck0=nidx[ckpts[0]]; ck1=nidx[ckpts[1]]
INF=10**9
# dp[t][state] = min cost ; state=(node,energy,risk,mask,prevcolor(0..3 or 4=start),stage,voucher)
# NOTE: reaching same state with lower cost dominates (arrival time = t fixed as loop var)
dp=[dict() for _ in range(deadline+1)]
start_state=(START,0,0,0,4,0,0)
dp[0][start_state]=0
for t in range(0,deadline+1):
    cur=dp[t]
    if not cur: continue
    for state,cost in list(cur.items()):
        node,en,risk,mask,prev,col_stage,vouch=state
        for (eid,dst,toll,dur,e_en,e_risk,col,period,phase,span) in adj[node]:
            nen=en+e_en; nrisk=risk+e_risk
            if nen>Ebudget or nrisk>Rbudget: continue
            # earliest legal departure >= t
            r=(t-phase)%period
            depart=t if r<span else t+(period-r)
            arr=depart+dur
            if arr>deadline: continue
            add=toll + (cfee if (prev!=4 and prev!=col) else 0)
            nmask=mask|(1<<col)
            nstage=col_stage
            nvouch=vouch
            if node==ck0 and col_stage==0:
                nstage=1
                if nvouch==0: nvouch=1
            elif node==ck1 and col_stage==1:
                nstage=2
            # transitions over voucher usage
            variants=[(add,nvouch)]
            if vouch==1 and col==pcolor:
                variants.append((max(0,toll-disc)+(cfee if (prev!=4 and prev!=col) else 0), 2))
            elif vouch==1 and col==pcolor:
                pass
            for addc,nv in variants:
                nstate=(dst,nen,nrisk,nmask,col,nstage,nv)
                nc=cost+addc
                old=dp[arr].get(nstate)
                if old is None or nc<old: dp[arr][nstate]=nc
    total_states=sum(len(d) for d in dp[:t+1])
    if t%10==0: print("t",t,"states at t",len(cur),"cum",total_states,flush=True)
# final: at END with stage 2, voucher 2, mask 15
best=None
for t in range(deadline+1):
    for state,cost in dp[t].items():
        node,en,risk,mask,prev,st,v=state
        if node==END and st==2 and v==2 and mask==0b1111:
            if best is None or cost<best[0]: best=(cost,t,state)
print("best (cost,arrival,state):",best)
print("total states:",sum(len(d) for d in dp))
