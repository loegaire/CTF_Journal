import sys, json, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq53_echoes_answer.txt').read().strip()+"\n"+open('seq53_residue_answer.txt').read().strip()
blocks=chain.get_seq(54,prev)
fd={n:d for n,d in blocks[0][1]}
pj=json.loads(fd['projection.json'])
W=pj['width']; H=pj['height']; MC=pj['max_cell']; RT=pj['row_totals']; CT=pj['column_totals']
meas=pj['measurements']; F=pj['faults']
ncell=W*H; nm=len(meas); nv=ncell+nm
M=300
rows=[]; lbs=[]; ubs=[]
for i in range(H):
    r=np.zeros(nv); r[i*W:(i+1)*W]=1
    rows.append(r); lbs.append(RT[i]); ubs.append(RT[i])
for j in range(W):
    r=np.zeros(nv); 
    for i in range(H): r[i*W+j]=1
    rows.append(r); lbs.append(CT[j]); ubs.append(CT[j])
for m_i,m in enumerate(meas):
    mask=np.array(m['mask'],dtype=float); rd=m['reading']
    r1=np.zeros(nv); r1[:ncell]=mask; r1[ncell+m_i]=-M
    rows.append(r1); lbs.append(-np.inf); ubs.append(rd)
    r2=np.zeros(nv); r2[:ncell]=-mask; r2[ncell+m_i]=-M
    rows.append(r2); lbs.append(-np.inf); ubs.append(-rd)
A=np.array(rows)
c=np.zeros(nv); c[ncell:]=1
lb=np.zeros(nv); ub=np.concatenate([np.full(ncell,MC), np.ones(nm)])
integrality=np.ones(nv)
res=milp(c=c, constraints=LinearConstraint(A, lbs, ubs), bounds=Bounds(lb,ub), integrality=integrality,
         options={'time_limit':120})
print("status",res.status,res.message,"fun",res.fun)
if res.x is None: raise SystemExit
x=res.x[:ncell].round().astype(int).reshape(H,W)
print("grid:")
for r in x: print("  ",r.tolist())
digs="".join(str(v) for v in x.reshape(-1))
bad=[]
for m in meas:
    mask=m['mask']; rd=m['reading']
    val=sum(mask[k]*int(x[k//W][k%W]) for k in range(ncell))
    if val!=rd: bad.append(m['id'])
print("digits:",digs)
print("bad count",len(bad),"bad ids",sorted(bad))
ans=digs+"|"+",".join(sorted(bad))
print("ANSWER:",ans)
open('seq54_projcalc_answer.txt','w').write(ans+"\n")
# verify row/col
print("row sums",x.sum(axis=1).tolist(),"RT",RT)
print("col sums",x.sum(axis=0).tolist(),"CT",CT)
