import re, json, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
from collections import defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_034.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
s=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
jobs=s['jobs']; crews=s['crews']; fees=s['fees']; init=s['initial_travel']; tt=s['transfer_time']; tf=s['transfer_fee']; tcharge=s['travel_charge']
nj=len(jobs); nc=len(crews)
print("nj",nj,"nc",nc,"travel_charge",tcharge)
options=[]
for c in range(nc):
    ready=crews[c]['ready']
    for j1 in range(nj):
        if fees[c][j1] is None: continue
        start1=max(jobs[j1]['earliest'], ready+init[c][j1])
        fin1=start1+jobs[j1]['duration']
        if fin1>jobs[j1]['latest_finish']: continue
        for j2 in range(nj):
            if j2==j1 or fees[c][j2] is None: continue
            start2=max(jobs[j2]['earliest'], fin1+tt[j1][j2])
            fin2=start2+jobs[j2]['duration']
            if fin2>jobs[j2]['latest_finish']: continue
            cost=fees[c][j1]+fees[c][j2]+tf[j1][j2]+init[c][j1]*tcharge
            occ=set()
            if jobs[j1]['equipment']: occ.update(range(start1,fin1))
            if jobs[j2]['equipment']: occ.update(range(start2,fin2))
            options.append({'c':c,'j1':j1,'j2':j2,'cost':cost,'occ':frozenset(occ),'s1':start1,'f1':fin1,'s2':start2,'f2':fin2})
print("total feasible options",len(options),"per crew", {c:sum(1 for o in options if o['c']==c) for c in range(nc)})
for c in range(nc):
    print("crew",c,"options sample",[(o['j1'],o['j2'],o['cost'],sorted(o['occ'])[:5]) for o in options if o['c']==c][:5])
# MILP
nopt=len(options)
c_obj=np.array([o['cost'] for o in options],dtype=float)
# constraints: crew sums =1, job sums=1, rig times <=1
rows=[]; blo=[]; bhi=[]
for c in range(nc):
    rows.append([(i,1) for i,o in enumerate(options) if o['c']==c]); blo.append(1); bhi.append(1)
for j in range(nj):
    rows.append([(i,1) for i,o in enumerate(options) if o['j1']==j or o['j2']==j]); blo.append(1); bhi.append(1)
alltimes=sorted(set(t for o in options for t in o['occ']))
print("rig time range",alltimes[0],alltimes[-1],"ntimes",len(alltimes))
for t in alltimes:
    rows.append([(i,1) for i,o in enumerate(options) if t in o['occ']]); blo.append(-np.inf); bhi.append(1)
A=lil_matrix((len(rows),nopt))
for rr,coeff in enumerate(rows):
    for i,v in coeff: A[rr,i]=v
print("milp vars",nopt,"constraints",len(rows))
res=milp(c=c_obj, constraints=LinearConstraint(A.tocsr(),np.array(blo),np.array(bhi)), integrality=np.ones(nopt), bounds=Bounds(np.zeros(nopt),np.ones(nopt)), options={'time_limit':300})
print("status",res.status,res.message,"fun",res.fun)
if res.x is None: raise SystemExit
chosen=[i for i in range(nopt) if res.x[i]>0.5]
print("chosen count",len(chosen))
sel={}
for i in chosen:
    o=options[i]; sel[o['c']]=o
for c in range(nc):
    o=sel[c]; print("C%02d"%c, "J%02d>J%02d"%(o['j1'],o['j2']),"cost",o['cost'],"times",o['s1'],o['f1'],o['s2'],o['f2'],"occ",sorted(o['occ']))
print("total cost",sum(o['cost'] for o in sel.values()))
optcost=int(round(res.fun))
print("optcost",optcost)
import pickle
pickle.dump({'options':options,'optcost':optcost,'sel':sel}, open('red_dispatch_state.pkl','wb'))
