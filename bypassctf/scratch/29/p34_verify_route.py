import json
from collections import defaultdict
net=json.load(open('rec15_art1_1_network.json'))
sched=json.load(open('p32_gate_sched.json'))
nodes=net['nodes']; idx={n:i for i,n in enumerate(nodes)}
E=net['edges']
bynodes=defaultdict(list)
for e in E: bynodes[(e[1],e[2])].append(e)
seq="N00>N06>N10>N11>N17>N24>N31>N35".split('>')
vid_target="Q088"
energy=net['energy']; risk=net['risk']; deadline=net['deadline']
permit_color=net['permit_color']; discount=net['permit_discount']; change_fee=net['change_fee']
SCH={g:(p,a,s) for g,(p,a,s) in sched.items()}
def earliest_legal(t,gate):
    p,a,s=SCH[gate]; d=(t-a)%p
    return t if d<s else t+(p-d)
t=0; en=rk=0; cost=0; colmask=0; last=None; total_toll=0; chg=0; disc=0
print("start",seq[0],"t=0")
for k in range(len(seq)-1):
    u,v=seq[k],seq[k+1]
    opts=bynodes[(u,v)]
    # pick edge; if multiple choose? print all
    print("segment",u,"->",v,"num edges",len(opts))
    e=opts[0]
    eid,o,d,toll,dur,ee,rr,col,gate=e
    dep=earliest_legal(t,gate); arr=dep+dur
    ch=0 if last is None or last==col else change_fee
    use = (eid==vid_target)
    eff=max(0,toll-discount) if use else toll
    print(f"  edge {eid} {u}->{v} toll={toll} dur={dur} en={ee} rk={rr} col={col} gate={gate} sched={SCH[gate]} dep={dep} arr={arr} change={ch} useVoucher={use} efftoll={eff}")
    t=arr; en+=ee; rk+=rr; colmask|=1<<col; last=col
    total_toll+=eff; chg+=ch
    if use: disc=min(toll,discount)
print("arrival",t,"<= deadline",deadline,"energy",en,"<=",energy,"risk",rk,"<=",risk,"white",colmask)
print("total_toll",total_toll,"change fees",chg,"discount",disc,"sum",total_toll+chg)
print("checkpoints visited:", "N11" in seq, "N24" in seq, "N11 pos",seq.index('N11'),"N24 pos",seq.index('N24'),"vid pos edge index?",[i for i in range(len(seq)-1) if bynodes[(seq[i],seq[i+1])][0][0]==vid_target])
print("edge order:",[bynodes[(seq[i],seq[i+1])][0][0] for i in range(len(seq)-1)])
