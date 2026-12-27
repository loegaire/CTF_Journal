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
def next_depart(a, per, pha, span):
    r=(a-pha)%per
    return a if r<span else a + (per-r)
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
def transitions(s):
    node,e,r,mask,last,vs,cp,t = unpack(s)
    out=[]
    if node==END: return out
    for (eid,v,toll,dur,en,rk,col,per,pha,span) in adj[node]:
        e2=e+en; r2=r+rk
        if e2>E_BUD or r2>R_BUD: continue
        t2=next_depart(t,per,pha,span)+dur
        if t2>DEADLINE: continue
        cp2=cp; vs2=vs
        if v==CP[0] and cp2==0:
            cp2=1; vs2=1
        elif v==CP[1]:
            if cp2==0: continue
            if cp2==1: cp2=2
        mask2=mask | (1<<col)
        fee = FEE if (last!=4 and last!=col) else 0
        basecost = toll + fee
        opts=[(vs2, basecost, False)]
        if vs2==1 and col==PC:
            opts.append((2, basecost - min(PD,toll), True))
        for vs3,cst,applied in opts:
            s2=pack(v,e2,r2,mask2,col,vs3,cp2,t2)
            out.append((v,eid,s2,cst,applied))
    return out

start=pack(0,0,0,0,4,0,0,0)
INF=10**9
dist={start:0}
pq=[(0,0,start)]
best_cost=None; term=[]
while pq:
    c,_,s=heapq.heappop(pq)
    if dist.get(s,INF)!=c: continue
    if best_cost is not None and c>best_cost: break
    node,e,r,mask,last,vs,cp,t = unpack(s)
    if node==END and cp==2 and vs==2 and mask==15:
        if best_cost is None or c<best_cost:
            best_cost=c; term=[s]
        elif c==best_cost: term.append(s)
        continue
    for v,eid,s2,cst,applied in transitions(s):
        nc=c+cst
        if nc < dist.get(s2,INF):
            dist[s2]=nc; heapq.heappush(pq,(nc,_,s2))
print("best cost",best_cost,"terminal states",len(term), [unpack(s) for s in term])
T=term[0]
# backward lex suffix over tight DAG
buckets=defaultdict(list)
for s,c in dist.items():
    if c<=best_cost:
        buckets[unpack(s)[7]].append(s)
suffix={T: ()}
for t in range(DEADLINE,-1,-1):
    for s in buckets.get(t,[]):
        if s in suffix:  # T
            continue
        node,e,r,mask,last,vs,cp,tt=unpack(s)
        if node==END: continue
        bestseq=None
        for v,eid,s2,cst,applied in transitions(s):
            if dist.get(s2,INF)==dist[s]+cst and s2 in suffix:
                cand=(v,)+suffix[s2]
                if bestseq is None or cand<bestseq:
                    bestseq=cand
        if bestseq is not None:
            suffix[s]=bestseq
print("start in suffix:", start in suffix)
if start in suffix:
    seq=(0,)+suffix[start]
    node_seq=[nodes[i] for i in seq]
    print("node seq:", ">".join(node_seq))
    print("len", len(node_seq), "end", node_seq[-1])
    # compute edges & voucher options
    e_by_uv={}
    for e in edges:
        e_by_uv[(nidx[e[1]], nidx[e[2]])]=e
    route_edges=[e_by_uv[(seq[i],seq[i+1])] for i in range(len(seq)-1)]
    tot_tolls=sum(e[3] for e in route_edges)
    fees=0
    for i in range(1,len(route_edges)):
        if route_edges[i][7]!=route_edges[i-1][7]: fees+=FEE
    print("sum tolls",tot_tolls,"fees",fees,"base total",tot_tolls+fees)
    # simulate to find checkpoint visit index and candidate voucher edges
    # find first visit to CP[0]
    cp0_pos=None
    for i,vi in enumerate(seq):
        if vi==CP[0]: cp0_pos=i; break
    cands=[]
    for i,e in enumerate(route_edges):
        # edge i goes seq[i]->seq[i+1]; voucher must be a later edge after visiting N15 => seq[i+1] onward? edge after arrival at N15: the edge e at index i is after visiting N15 if cp0_pos <= i (N15 is seq[cp0_pos], and edge i starts at seq[i]>=cp0_pos)
        if cp0_pos is not None and i>=cp0_pos and e[7]==PC:
            disc=min(PD,e[3])
            total=tot_tolls+fees-disc
            cands.append((e[0], total, disc, e[3]))
    print("voucher candidates:", cands)
    matches=[c for c in cands if c[1]==best_cost]
    print("matches cost", best_cost, ":", matches)
    if matches:
        best_match=sorted(matches, key=lambda c:c[0])[0]
        eid=best_match[0]
        ans=">".join(node_seq)+"|"+eid+"|"+str(best_cost)+"|"+str(unpack(T)[7])
        print("ANSWER:", ans)
        open('p12_transit_ans.txt','w').write(ans)
