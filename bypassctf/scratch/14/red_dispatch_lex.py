import pickle, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

st=pickle.load(open('red_dispatch_state.pkl','rb'))
options=st['options']; Cstar=st['optcost']
nopt=len(options); nc=7; nj=14
# base constraint rows (same as before)
base_rows=[]; base_blo=[]; base_bhi=[]
for c in range(nc):
    base_rows.append([(i,1) for i,o in enumerate(options) if o['c']==c]); base_blo.append(1); base_bhi.append(1)
for j in range(nj):
    base_rows.append([(i,1) for i,o in enumerate(options) if o['j1']==j or o['j2']==j]); base_blo.append(1); base_bhi.append(1)
alltimes=sorted(set(t for o in options for t in o['occ']))
for t in alltimes:
    base_rows.append([(i,1) for i,o in enumerate(options) if t in o['occ']]); base_blo.append(-np.inf); base_bhi.append(1)
# add cost <= Cstar
base_rows.append([(i,o['cost']) for i,o in enumerate(options)]); base_blo.append(-np.inf); base_bhi.append(Cstar)
integrality=np.ones(nopt); bounds=Bounds(np.zeros(nopt),np.ones(nopt))

def solve(rows,blo,bhi,obj):
    A=lil_matrix((len(rows),nopt))
    for rr,coeff in enumerate(rows):
        for i,v in coeff:
            if v: A[rr,i]=v
    res=milp(c=obj, constraints=LinearConstraint(A.tocsr(),np.array(blo),np.array(bhi)), integrality=integrality, bounds=bounds, options={'time_limit':120})
    return res

rows=list(base_rows); blo=list(base_blo); bhi=list(base_bhi)
fixed=[]; chosen={}
for c in range(nc):
    opts_c=[i for i,o in enumerate(options) if o['c']==c]
    # minimize j1 for crew c
    obj=np.zeros(nopt)
    for i in opts_c: obj[i]=options[i]['j1']
    res=solve(rows,blo,bhi,obj)
    if res.x is None: print("infeasible at crew",c,"j1"); break
    v1=int(round(res.fun))
    rows.append([(i,1) for i in opts_c if options[i]['j1']==v1]); blo.append(1); bhi.append(1)  # force that j1 used (exactly one option for crew chosen: sum of options with j1=v1 =1)
    # also add constraint sum_{opts with j1 != v1} =0? Since crew sum=1, forcing sum_{j1=v1}=1 ensures chosen has j1=v1.
    # minimize j2 among options with j1==v1
    obj2=np.zeros(nopt)
    for i in opts_c:
        if options[i]['j1']==v1: obj2[i]=options[i]['j2']
    res2=solve(rows,blo,bhi,obj2)
    if res2.x is None: print("infeasible at crew",c,"j2"); break
    v2=int(round(res2.fun))
    rows.append([(i,1) for i in opts_c if options[i]['j1']==v1 and options[i]['j2']==v2]); blo.append(1); bhi.append(1)
    # verify uniqueness option
    match=[i for i in opts_c if options[i]['j1']==v1 and options[i]['j2']==v2]
    print("crew",c,"lex pair -> J%02d>J%02d"%(v1,v2),"matching options",len(match),"cost",sum(options[i]['cost'] for i in match))
    assert len(match)==1
    chosen[c]=options[match[0]]
print("FINAL:")
for c in range(nc):
    o=chosen[c]; print("C%02d"%c,"J%02d>J%02d"%(o['j1'],o['j2']),"cost",o['cost'])
total=sum(chosen[c]['cost'] for c in range(nc))
print("total",total,"Cstar",Cstar)
# construct answer
parts=[f"C{c:02d}:J{chosen[c]['j1']:02d}>J{chosen[c]['j2']:02d}" for c in range(nc)]
ans='|'.join(parts)+f"|{total}"
print("ANSWER:",ans)
open('reddispatch_answer.txt','w').write(ans)
