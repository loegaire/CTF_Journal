import json, numpy as np
from collections import defaultdict
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

j=json.load(open('rec14_art1_0_schedule.json'))
jobs=j['jobs']; crews=j['crews']; fees=j['fees']; init=j['initial_travel']; tt=j['transfer_time']; tf=j['transfer_fee']; tc=j['travel_charge']
N=len(jobs); C=len(crews)

triples=[]  # global list
crew_triples=defaultdict(list)
for ci,cr in enumerate(crews):
    for a in range(N):
        if fees[ci][a] is None: continue
        s1=max(jobs[a]['earliest'], cr['ready']+init[ci][a]); f1=s1+jobs[a]['duration']
        if f1>jobs[a]['latest_finish']: continue
        for b in range(N):
            if b==a or fees[ci][b] is None: continue
            s2=max(jobs[b]['earliest'], f1+tt[a][b]); f2=s2+jobs[b]['duration']
            if f2>jobs[b]['latest_finish']: continue
            cost=fees[ci][a]+fees[ci][b]+tf[a][b]+init[ci][a]*tc
            eq=[]
            if jobs[a]['equipment']: eq.append((s1,f1))
            if jobs[b]['equipment']: eq.append((s2,f2))
            idx=len(triples)
            triples.append(dict(crew=ci,a=a,b=b,s1=s1,f1=f1,s2=s2,f2=f2,cost=cost,eq=tuple(eq)))
            crew_triples[ci].append(idx)
T=len(triples)
print("triples",T)

# conflict pairs (different crew, equipment interval overlap)
def overlap(e1,e2):
    return e1[0] < e2[1] and e2[0] < e1[1]
conf=[]
for i in range(T):
    ti=triples[i]
    if not ti['eq']: continue
    for k in range(i+1,T):
        tk=triples[k]
        if tk['crew']==ti['crew'] or not tk['eq']: continue
        if any(overlap(e1,e2) for e1 in ti['eq'] for e2 in tk['eq']):
            conf.append((i,k))
print("conflict pairs",len(conf))

# Build constraint matrix
rows=[]; lbs=[]; ubs=[]
# crew equalities: C rows
# job equalities: N rows
# conflict rows: len(conf)
nrows=C+N+len(conf)
A=lil_matrix((nrows,T))
b_l=np.zeros(nrows); b_u=np.zeros(nrows)
for ci in range(C):
    for t in crew_triples[ci]: A[ci,t]=1
    b_l[ci]=1; b_u[ci]=1
for ji in range(N):
    r=C+ji
    for t in range(T):
        if triples[t]['a']==ji or triples[t]['b']==ji: A[r,t]=1
    b_l[r]=1; b_u[r]=1
for qi,(i,k) in enumerate(conf):
    r=C+N+qi
    A[r,i]=1; A[r,k]=1
    b_l[r]=-np.inf; b_u[r]=1
A=A.tocsr()
cost=np.array([t['cost'] for t in triples],dtype=float)
integ=np.ones(T)
bounds=Bounds(np.zeros(T),np.ones(T))
cons=LinearConstraint(A,b_l,b_u)
print("running initial MILP...")
res=milp(c=cost, integrality=integ, bounds=bounds, constraints=cons, options={'presolve':True})
print("status",res.status,res.message,"fun",res.fun)
assert res.success
sol=res.x>0.5
chosen=[i for i in range(T) if sol[i]]
print("chosen triples:",[(triples[i]['crew'],triples[i]['a'],triples[i]['b'],triples[i]['cost']) for i in chosen])
OPT=round(res.fun)
print("OPT",OPT)

# Lex tie-break: sequential MILP minimizes rank of crew c pair with total cost == OPT and prior crews fixed.
# Add cost equality row
A2=lil_matrix((nrows+1,T))
import scipy.sparse as sp
A2[:nrows]=A; A2[nrows,:]=cost.reshape(1,-1)
b_l2=np.append(b_l,OPT); b_u2=np.append(b_u,OPT)
A2=A2.tocsr(); cons2=LinearConstraint(A2,b_l2,b_u2)

def rank(t): return triples[t]['a']*N+triples[t]['b']
fixed={}  # crew -> triple idx
for c in range(C):
    cvec=np.zeros(T)
    for t in crew_triples[c]: cvec[t]=rank(t)
    # fix previous crews: add constraints x_t = 1 for chosen triple of each prior crew
    # We can enforce by setting bounds of those vars to [1,1].
    lb=np.zeros(T); ub=np.ones(T)
    for d,t in fixed.items(): lb[t]=1; ub[t]=1
    r=milp(c=cvec, integrality=integ, bounds=Bounds(lb,ub), constraints=cons2, options={'presolve':True})
    assert r.success, (c, r.status, r.message)
    sel=[t for t in crew_triples[c] if r.x[t]>0.5]
    assert len(sel)==1, sel
    fixed[c]=sel[0]
    print("crew",c,"lex pick:",(triples[sel[0]]['a'],triples[sel[0]]['b']),"cost",triples[sel[0]]['cost'],"rankscore",round(r.fun))
# final
print("\nFINAL solution:")
tot=0; parts=[]; eqs=[]
for c in range(C):
    t=triples[fixed[c]]
    assert t['crew']==c
    tot+=t['cost']
    parts.append(f"C{c:02d}:J{t['a']:02d}>J{t['b']:02d}")
    eqs+= list(t['eq'])
    print(parts[-1],"s1,f1",t['s1'],t['f1'],"s2,f2",t['s2'],t['f2'],"cost",t['cost'],"eq",t['eq'])
# verify jobs once
aj=[triples[fixed[c]][x] for c in range(C) for x in ('a','b')]
assert sorted(aj)==list(range(N)), sorted(aj)
# verify rig overlap
for x in range(len(eqs)):
    for y in range(x+1,len(eqs)):
        assert not overlap(eqs[x],eqs[y]), (eqs[x],eqs[y])
print("total cost",tot,"== OPT",OPT)
ans="|".join(parts)+"|"+str(tot)
print("ANSWER:",ans)
open('p30_schedule_ans.txt','w').write(ans)
