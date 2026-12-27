import json, heapq, sys
from collections import defaultdict

net=json.load(open('rec15_art1_1_network.json'))
sched=json.load(open('p32_gate_sched.json'))
nodes=net['nodes']; idx={n:i for i,n in enumerate(nodes)}
E=net['edges']
out=defaultdict(list)
for e in E:
    eid,o,d,toll,dur,en,rk,col,gate=e
    out[idx[o]].append(dict(eid=eid,dst=idx[d],toll=toll,dur=dur,en=en,rk=rk,col=col,gate=gate))
checkpoints=[idx[c] for c in net['checkpoints']]
energy=net['energy']; risk=net['risk']; deadline=net['deadline']
permit_color=net['permit_color']; discount=net['permit_discount']; change_fee=net['change_fee']
start=idx[nodes[0]]; end=idx[nodes[-1]]
SCH={g:(p,a,s) for g,(p,a,s) in sched.items()}

def earliest_legal(t, gate):
    p,a,s=SCH[gate]
    d=(t-a)%p
    if d<s: return t
    return t + (p-d)

def solve(mode, maxpop=20_000_000, verbose=True):
    # state: (node,time,energy,risk,cmask,lastcol,ckmask,vstatus)
    start_state=(start,0,0,0,0,4,0,0)
    pq=[(0, 0, (start,), '', start_state)]  # (cost, arrival, seq tuple, vid str, state)
    best={start_state:(0,(start,),'')}
    popped=0
    while pq:
        cost,arr,seq,vid,state=heapq.heappop(pq)
        if best.get(state)!=(cost,seq,vid): continue
        popped+=1
        if popped%200000==0 and verbose: print("  popped",popped,"pq",len(pq),"states",len(best),file=sys.stderr)
        if popped>maxpop:
            print("MAXPOP reached"); return None
        node,time,en,rk,cm,lc,ckm,vs=state
        if node==end and ckm==3 and cm==15 and vs==2:
            return dict(cost=cost,arr=arr,seq=seq,vid=vid,state=state,popped=popped,states=len(best))
        for ed in out[node]:
            nen=en+ed['en']; nrk=rk+ed['rk']
            if nen>energy or nrk>risk: continue
            dep=earliest_legal(time, ed['gate'])
            na=dep+ed['dur']
            if na>deadline: continue
            col=ed['col']
            ncm=cm | (1<<col)
            nlc=col
            nckm=ckm
            if ed['dst']==checkpoints[0]: nckm |= 1
            if ed['dst']==checkpoints[1]: nckm |= 2
            nvs_base=vs
            if mode=='listed':
                if vs==0 and ed['dst']==checkpoints[0]: nvs_base=1
            elif mode=='firstvisited':
                if vs==0 and ed['dst'] in checkpoints and ckm==0: nvs_base=1
            else: raise Exception(mode)
            change = change_fee if (lc!=4 and col!=lc) else 0
            options=[]
            if vs!=1 or col!=permit_color:
                options.append((ed['toll']+change, nvs_base, vid))
            else:
                # voucher available and edge color permit: can use or not
                options.append((ed['toll']+change, nvs_base, vid))
                options.append((max(0,ed['toll']-discount)+change, 2, ed['eid']))
            for inc,nvs,nvid in options:
                nst=(ed['dst'],na,nen,nrk,ncm,nlc,nckm,nvs)
                ncost=cost+inc
                nseq=seq+(ed['dst'],)
                lab=(ncost,nseq,nvid)
                if nst not in best or lab < best[nst]:
                    best[nst]=lab
                    heapq.heappush(pq,(ncost,na,nseq,nvid,nst))
    return None

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'listed'
    print("MODE",mode)
    r=solve(mode)
    if r:
        print("RESULT cost",r['cost'],"arr",r['arr'],"vid",r['vid'],"popped",r['popped'],"states",r['states'])
        print("seq",">".join(nodes[i] for i in r['seq']))
        print("final state",r['state'])
        print("colors?", )
    else:
        print("NO SOLUTION")
