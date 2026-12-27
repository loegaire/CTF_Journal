import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, heapq, time
from collections import defaultdict
from chainlib import parse_record
plain=open('chunk7_plain.bin','rb').read()
title,arts=parse_record(7,plain)
obs=arts[0]['obs'][0]['json']
nodes=obs['nodes']; nidx={n:i for i,n in enumerate(nodes)}
edges=obs['edges']
adj=defaultdict(list)
for e in edges:
    eid,u,v,toll,dur,en,rk,col,per,pha,span=e
    adj[nidx[u]].append((eid, nidx[v], toll, dur, en, rk, col, per, pha, span))
E_BUD=obs['energy']; R_BUD=obs['risk']; DEADLINE=obs['deadline']; PC=obs['permit_color']; PD=obs['permit_discount']; FEE=obs['change_fee']
CP=[nidx[x] for x in obs['checkpoints']]
N=len(nodes); END=nidx[nodes[-1]]
print("CP",CP,"END",END,"budgets",E_BUD,R_BUD,DEADLINE)
def next_depart(a, per, pha, span):
    r=(a-pha)%per
    return a if r<span else a + (per-r)
# pack: node 6 | e 6 | r 6 | mask 4 | last 3 | vs 2 | cp 2 | t 7
def pack(node,e,r,mask,last,vs,cp,t):
    return (((((((node*49+e)*33+r)*16+mask)*5+last)*3+vs)*3+cp)*128+t)
def unpack(k):
    t=k%128; k//=128
    cp=k%3; k//=3
    vs=k%3; k//=3
    last=k%5; k//=5
    mask=k%16; k//=16
    r=k%33; k//=33
    e=k%49; k//=49
    node=k
    return node,e,r,mask,last,vs,cp,t
start=pack(0,0,0,0,4,0,0,0)
INF=10**9
dist={start:0}
pq=[(0,0,start)]
pop=0; best_cost=None; best_time=None; term_states=[]
t0=time.time()
while pq:
    c,_,s=heapq.heappop(pq)
    if dist.get(s,INF)!=c: continue
    if best_cost is not None and c>best_cost: break
    pop+=1
    node,e,r,mask,last,vs,cp,t = unpack(s)
    if node==END and cp==2 and vs==2 and mask==15:
        if best_cost is None or c<best_cost:
            best_cost=c; best_time=t; term_states=[s]
        elif c==best_cost:
            term_states.append(s)
            if t<best_time: best_time=t
        continue
    if node==END: continue  # dead end
    for (eid,v,toll,dur,en,rk,col,per,pha,span) in adj[node]:
        e2=e+en; r2=r+rk
        if e2>E_BUD or r2>R_BUD: continue
        t2=next_depart(t,per,pha,span)+dur
        if t2>DEADLINE: continue
        # checkpoint logic
        cp2=cp; vs2=vs
        if v==CP[0] and cp2==0:
            cp2=1; vs2=1
        elif v==CP[1]:
            if cp2==0: continue
            if cp2==1: cp2=2
        mask2=mask | (1<<col)
        fee = FEE if (last!=4 and last!=col) else 0
        basecost = toll + fee
        opts=[(vs2, basecost)]
        if vs2==1 and col==PC:
            opts.append((2, basecost - min(PD,toll)))
        for vs3,cst in opts:
            s2=pack(v,e2,r2,mask2,col,vs3,cp2,t2)
            nc=c+cst
            if nc < dist.get(s2,INF):
                dist[s2]=nc
                heapq.heappush(pq,(nc,t2,s2))
print("popped",pop,"dist size",len(dist),"time %.1fs"%(time.time()-t0))
print("best_cost",best_cost,"best_time",best_time,"num terminal states at best cost:",len(term_states))
print("terminal states times:", sorted(set(unpack(s)[7] for s in term_states))[:20])
json.dump({'best_cost':best_cost,'best_time':best_time}, open('p12_best.json','w'))
