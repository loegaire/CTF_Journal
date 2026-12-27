import re,json,numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_055.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])
j=obj[0]['json']
W=j['width']; H=j['height']; maxc=j['max_cell']; rt=j['row_totals']; ct=j['column_totals']; meas=j['measurements']; faults=j['faults']
n=W*H; m=len(meas)
print("W",W,"H",H,"maxc",maxc,"rt",rt,"ct",ct,"meas",m,"faults",faults)
# stats
lens=[sum(1 for v in q['mask'] if v) for q in meas]
print("mask nonzero min/max/mean",min(lens),max(lens),sum(lens)/len(lens))
print("mask vals",sorted(set(v for q in meas for v in q['mask'])))
# variables: x0..x_{n-1} int [0,maxc], z0..z_{m-1} binary
nv=n+m
c=np.zeros(nv); c[n:]=1.0
lb=np.zeros(nv); ub=np.zeros(nv)
lb[:n]=0; ub[:n]=maxc
lb[n:]=0; ub[n:]=1
integrality=np.ones(nv)
rows=[]; lows=[]; highs=[]
def addrow(coefs,lo,hi):
    rows.append(coefs); lows.append(lo); highs.append(hi)
# row constraints
for r in range(H):
    co=[0.0]*nv
    for cc in range(W): co[r*W+cc]=1.0
    addrow(co,rt[r],rt[r])
# col constraints
for cc in range(W):
    co=[0.0]*nv
    for r in range(H): co[r*W+cc]=1.0
    addrow(co,ct[cc],ct[cc])
# each measurement outlier constraints
for k,q in enumerate(meas):
    mask=q['mask']; reading=q['reading']
    npos=sum(1 for v in mask if v==1); nneg=sum(1 for v in mask if v==-1)
    U=3*npos-reading; L=-3*nneg-reading
    # residual = sum mask*x - reading
    # r <= U*z -> sum mask*x - U*z <= reading
    co=[0.0]*nv
    for i,v in enumerate(mask):
        if v: co[i]=float(v)
    co[n+k]=-float(U)
    addrow(co,-np.inf,reading)
    # r >= L*z -> sum mask*x - L*z >= reading
    co=[0.0]*nv
    for i,v in enumerate(mask):
        if v: co[i]=float(v)
    co[n+k]=-float(L)
    addrow(co,reading,np.inf)
A=lil_matrix((len(rows),nv))
for i,row in enumerate(rows):
    for ci,val in enumerate(row):
        if val: A[i,ci]=val
A=A.tocsr()
cons=LinearConstraint(A,np.array(lows),np.array(highs))
print("solving MILP nv",nv,"nrows",len(rows))
res=milp(c=c,integrality=integrality,bounds=Bounds(lb,ub),constraints=cons,options={'time_limit':300,'mip_rel_gap':0})
print("status",res.status,res.message,"fun",res.fun)
x=np.rint(res.x[:n]).astype(int)
z=np.rint(res.x[n:]).astype(int)
print("x",x.tolist())
print("grid rows",[x[r*W:(r+1)*W].tolist() for r in range(H)])
# verify
print("row sums",[int(sum(x[r*W:(r+1)*W])) for r in range(H)],"target",rt)
print("col sums",[int(sum(x[r*W+cc] for r in range(H))) for cc in range(W)],"target",ct)
mism=[]
for k,q in enumerate(meas):
    val=sum(m*x[i] for i,m in enumerate(q['mask']))
    if val!=q['reading']: mism.append(q['id'])
print("nz",int(z.sum()),"mismatches",len(mism),mism)
# check z matches residual
zres=[k for k,q in enumerate(meas) if sum(m*x[i] for i,m in enumerate(q['mask']))!=q['reading']]
print("residual bad idx",zres,"ids",[meas[k]['id'] for k in zres])
ans=''.join(str(v) for v in x)+'|'+','.join(sorted(mism))
print("ANS",ans)
open('projection55_answer.txt','w').write(ans)
