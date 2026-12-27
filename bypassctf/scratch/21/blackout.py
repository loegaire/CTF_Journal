import json, collections, time
net=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq13_network.json'))
sched=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/gate_schedules.json'))
nodes=net['nodes']; edges=net['edges']; cps=net['checkpoints']
EB=net['energy']; RB=net['risk']; DL=net['deadline']
PC=net['permit_color']; PD=net['permit_discount']; CF=net['change_fee']
CP0,CP1=cps[0],cps[1]
idx={n:i for i,n in enumerate(nodes)}
out=collections.defaultdict(list)
for e in edges: out[e[1]].append(e)
print("nodes",len(nodes),"edges",len(edges),"cps",cps,"budgets",EB,RB,DL,"PC",PC,"PD",PD,"CF",CF)

def wait_time(t,g):
    p,a,s=sched[g]
    r=(t-a)%p
    return t if r<s else t+(p-r)

# label: (energy, risk, time, colormask, cpmask, vu, lastcolor, cost, seq, vedge)
# process nodes in topological (index) order
front=collections.defaultdict(list)
front[nodes[0]].append((0,0,0,0,0,0,-1,0,(nodes[0],),''))
t0=time.time()
maxlabels=0
for ui,u in enumerate(nodes):
    labels=front[u]
    maxlabels=max(maxlabels,len(labels))
    print("node",u,"labels",len(labels),"elapsed",round(time.time()-t0,2))
    if not labels: continue
    for e in out[u]:
        eid,orig,dest,toll,dur,en,rk,col,gate=e
        for (E,R,T,cm,cpm,vu,lc,cost,seq,vedge) in labels:
            nE=E+en; nR=R+rk
            if nE>EB or nR>RB: continue
            dep=wait_time(T,gate)
            arr=dep+dur
            if arr>DL: continue
            ncm=cm | (1<<col)
            ncpm=cpm | (1<<0 if dest==CP0 else 0) | (1<<1 if dest==CP1 else 0)
            chg=0 if lc==-1 or lc==col else CF
            opts=[]
            # option no voucher
            opts.append((vu, cost + toll + chg, vedge))
            if vu==0 and (cpm & 1) and col==PC:
                # use voucher
                toll_eff=max(0,toll-PD)
                opts.append((1, cost + toll_eff + chg, eid))
            for (nvu,ncost,nvedge) in opts:
                front[dest].append((nE,nR,arr,ncm,ncpm,nvu,col,ncost,seq+(dest,),nvedge))
    # prune labels at nodes already processed? we prune destination after collecting? 
    # prune front[u] not needed now
print("raw done, maxlabels",maxlabels,"time",time.time()-t0)

# Evaluate goal labels
goals=[]
for lab in front[nodes[-1]]:
    E,R,T,cm,cpm,vu,lc,cost,seq,vedge=lab
    if cpm!=3 or cm!=15 or vu!=1: continue
    goals.append(lab)
print("num goal labels",len(goals))
# objective: (cost, time, seq, vedge)
def key(lab):
    E,R,T,cm,cpm,vu,lc,cost,seq,vedge=lab
    return (cost, T, seq, vedge)
best=min(goals,key=key)
E,R,T,cm,cpm,vu,lc,cost,seq,vedge=best
print("BEST: cost",cost,"arrival",T,"seq",seq,"vedge",vedge,"energy",E,"risk",R)
# Count how many tie on cost only and cost+arrival
mincost=min(g[7] for g in goals)
print("min cost",mincost,"n at mincost",sum(1 for g in goals if g[7]==mincost))
minarr=min(g[2] for g in goals if g[7]==mincost)
print("min arrival at mincost",minarr,"n",sum(1 for g in goals if g[7]==mincost and g[2]==minarr))
best2=[g for g in goals if g[7]==mincost and g[2]==minarr]
best2.sort(key=lambda g:(g[8],g[9]))
for g in best2[:5]:
    print("  seq",g[8],"vedge",g[9],"E",g[0],"R",g[1], "time",g[2])
# Build answer
gates=';'.join(f"{g}:{sched[g][0]},{sched[g][1]},{sched[g][2]}" for g in sorted(sched))
ans=f"{gates}|"+ '>'.join(seq) + f"|{vedge}|{cost}|{T}"
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq13_blackout_answer.txt','w').write(ans)
