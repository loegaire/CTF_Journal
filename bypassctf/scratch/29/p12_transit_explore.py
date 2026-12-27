import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, time
from collections import defaultdict, deque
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
print("CP", CP, "budgets", E_BUD, R_BUD, DEADLINE, "permit", PC, PD, "fee", FEE)
def next_depart(a, per, pha, span):
    r=(a-pha)%per
    if r<span: return a
    return a + (per-r)
# forward reachability
start=(0, 0,0, 1<<-1 if False else 0, 4, 0, 0, 0)  # node,e,r,mask,last(4=none),vstate,cp,t
seen={start}
# use buckets by time for topological BFS
buckets=defaultdict(set); buckets[0].add(start)
count=0
t0=time.time()
for t in range(0, DEADLINE+1):
    for st in list(buckets.get(t, ())):
        node,e,r,mask,last,vs,cp,tt = st
        if tt!=t: continue
        for (eid,v,toll,dur,en,rk,col,per,pha,span) in adj[node]:
            t2=next_depart(t, per, pha, span)+dur
            if t2>DEADLINE: continue
            e2=e+en; r2=r+rk
            if e2>E_BUD or r2>R_BUD: continue
            # checkpoint/voucher update
            cp2=cp; vs2=vs
            if v==CP[0] and cp2==0:
                cp2=1; vs2=1
            elif v==CP[1]:
                if cp2==0: continue  # out of order
                if cp2==1: cp2=2
            mask2=mask | (1<<col)
            # two voucher options
            opts=[(vs2,0)]
            if vs2==1 and col==PC:
                opts.append((2, min(PD,toll)))
            for (vs3,red) in opts:
                st2=(v, e2, r2, mask2, col, vs3, cp2, t2)
                if st2 not in seen:
                    seen.add(st2); buckets[t2].add(st2)
        count+=1
print("reachable states:", len(seen), "processed", count, "time %.1fs"%(time.time()-t0))
# how many terminal-valid states
term=[s for s in seen if s[0]==nidx['N48'] and s[6]==2 and s[5]==2 and s[3]==15]
print("terminal valid states:", len(term))
if term:
    print("min/max time at N48:", min(s[7] for s in term), max(s[7] for s in term))
    print("sample:", term[:5])
