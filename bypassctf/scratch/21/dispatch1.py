import sys, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('/home/thinh/ctf/bypassctf/scratch/21/seq24_cargo_answer.txt').read().strip()+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq24_inventory_answer.txt').read().strip()
blocks=chain.get_seq(25,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
sch=json.loads(fd['schedule.json'])
jobs=sch['jobs']; crews=sch['crews']; fees=sch['fees']; itrav=sch['initial_travel']; tt=sch['transfer_time']; tf=sch['transfer_fee']; tc=sch['travel_charge']
NJ=len(jobs); NC=len(crews)
def schedule(c,a,b):
    cc=crews[c]['ready']; fa=fees[c][a]; fb=fees[c][b]
    if fa is None or fb is None: return None
    sa=max(jobs[a]['earliest'], cc+itrav[c][a]); fia=sa+jobs[a]['duration']
    if fia>jobs[a]['latest_finish']: return None
    sb=max(jobs[b]['earliest'], fia+tt[a][b]); fib=sb+jobs[b]['duration']
    if fib>jobs[b]['latest_finish']: return None
    cost=fa+fb+tf[a][b]+itrav[c][a]*tc
    return (sa,fia,sb,fib,cost)
# options per crew: list of dicts
opts=[]
for c in range(NC):
    L=[]
    for a in range(NJ):
        for b in range(NJ):
            if a==b: continue
            r=schedule(c,a,b)
            if r is None: continue
            sa,fia,sb,fib,cost=r
            # equipment intervals for a and b
            eqints=[]
            if jobs[a]['equipment']: eqints.append((sa,fia))
            if jobs[b]['equipment']: eqints.append((sb,fib))
            L.append({'a':a,'b':b,'cost':cost,'eq':eqints})
    opts.append(L)
print("options per crew:",[len(o) for o in opts])
# DP ignoring equipment: dp over crews and mask
INF=10**18
from functools import lru_cache
full=(1<<NJ)-1
# suffix DP: min cost to assign crews c..NC-1 to remaining jobs (ignoring equipment)
import sys
sys.setrecursionlimit(10000)
from functools import lru_cache
@lru_cache(maxsize=None)
def mincost(c, mask):
    if c==NC: return 0 if mask==full else INF
    best=INF
    for o in opts[c]:
        m=(1<<o['a'])|(1<<o['b'])
        if m & mask: continue
        r=mincost(c+1, mask|m)
        if r+o['cost']<best: best=r+o['cost']
    return best
print("unconstrained min cost:",mincost(0,0))
# reconstruct all optimal assignments (ignoring eq) with lexicographic tie-break
MP=mincost
def gen(c, mask, cost, vec):
    if c==NC: return [vec] if mask==full else []
    out=[]
    for o in opts[c]:
        m=(1<<o['a'])|(1<<o['b'])
        if m & mask: continue
        if o['cost']+MP(c+1, mask|m)==MP(c, mask):
            out+=gen(c+1, mask|m, cost+o['cost'], vec+[(o['a'],o['b'])])
    return out
if MP(0,0)<INF:
    sols=gen(0,0,0,[])
    print("num optimal (ignoring eq):",len(sols))
    sols_sorted=sorted(sols)
    print("lexicographically smallest opt:",sols_sorted[0])
    # check equipment validity for each
    def ok_eq(vec):
        ints=[]
        for c,(a,b) in enumerate(vec):
            r=schedule(c,a,b)
            sa,fia,sb,fib,cost=r
            if jobs[a]['equipment']: ints.append((sa,fia,c))
            if jobs[b]['equipment']: ints.append((sb,fib,c))
        # overlap between different crews
        for i in range(len(ints)):
            for j in range(i+1,len(ints)):
                a1,b1,c1=ints[i]; a2,b2,c2=ints[j]
                if c1!=c2 and a1<b2 and a2<b1: return False
        return True
    print("eq-valid count among optimal (ignoring eq) solutions:",sum(1 for s in sols if ok_eq(s)))
    print("smallest eq-valid:", next((s for s in sols_sorted if ok_eq(s)), None))
