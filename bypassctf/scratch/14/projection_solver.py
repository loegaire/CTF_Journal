import re, json, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_022.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
W,H,mx=j['width'],j['height'],j['max_cell']
rows=j['row_totals']; cols=j['column_totals']; meas=j['measurements']; faults=j['faults']
n=W*H; m=len(meas)
# vars: x[0..n-1] int 0..mx; z[0..m-1] binary
nv=n+m
c=np.zeros(nv); c[n:]=1.0
integrality=np.ones(nv)  # all integer (z bounds 0..1)
lb=np.zeros(nv); ub=np.zeros(nv); ub[:n]=mx; ub[n:]=1
A=lil_matrix((H+W+2*m, nv)); b_lo=[]; b_hi=[]
r=0
for i in range(H):
    for k in range(W): A[r, i*W+k]=1
    b_lo.append(rows[i]); b_hi.append(rows[i]); r+=1
for k in range(W):
    for i in range(H): A[r, i*W+k]=1
    b_lo.append(cols[k]); b_hi.append(cols[k]); r+=1
M=200
for i,mm in enumerate(meas):
    mask=mm['mask']; rd=mm['reading']
    # dot - M z <= rd ; -dot - M z <= -rd
    for k in range(n):
        if mask[k]: A[r,k]=mask[k]
    A[r,n+i]=-M
    b_lo.append(-np.inf); b_hi.append(rd); r+=1
    for k in range(n):
        if mask[k]: A[r,k]=-mask[k]
    A[r,n+i]=-M
    b_lo.append(-np.inf); b_hi.append(-rd); r+=1
print("constraint rows",r,"nv",nv)
res=milp(c=c, constraints=LinearConstraint(A.tocsr(), np.array(b_lo), np.array(b_hi)), integrality=integrality, bounds=Bounds(lb,ub), options={'time_limit':120})
print("status",res.status,res.message,"fun",res.fun,"mip_gap",getattr(res,'mip_gap',None))
if res.x is not None:
    xv=[int(round(v)) for v in res.x[:n]]
    zv=[int(round(v)) for v in res.x[n:]]
    print("grid digits", ''.join(map(str,xv)))
    for i in range(H): print(xv[i*W:(i+1)*W], "sum",sum(xv[i*W:(i+1)*W]))
    # compute actual violations
    viol=[]; bad_ids=[]
    for i,mm in enumerate(meas):
        dot=sum(mm['mask'][k]*xv[k] for k in range(n))
        if dot!=mm['reading']: viol.append((mm['id'],dot,mm['reading']))
    print("actual violations",len(viol),[v[0] for v in viol])
    print("z sum",sum(zv),"z==1",sum(1 for v in zv if v))
    print("viol details",viol)
    # verify totals
    print("row sums ok",[sum(xv[i*W:(i+1)*W]) for i in range(H)]==rows,"col sums ok",[sum(xv[i*W+k] for i in range(H)) for k in range(W)]==cols)
