import sys,json,time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import milp, LinearConstraint, Bounds

byseq=lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state=json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs=lib.parse(lib.decrypt(byseq,25,'\n'.join(state['24']).encode(),b'PI'))
d=json.loads(cs[1][1]['projection.json'])
W=d['width']; H=d['height']; M=d['max_cell']; rt=d['row_totals']; ct=d['column_totals']; meas=d['measurements']; faults=d['faults']
N=W*H; nm=len(meas)
print("N",N,"nm",nm,"faults",faults,"row totals",rt,"col",ct, "sum rt",sum(rt),"sum ct",sum(ct))
# vars: 2N (b0,b1 per cell), nm z
nv=2*N+nm
def b0(k): return 2*k
def b1(k): return 2*k+1
def zv(m): return 2*N+m
ri=[]; ci=[]; vv=[]; lb=[]; ub=[]; con=0
def addrow(entries,l,u):
    global con
    for (j,val) in entries: ri.append(con); ci.append(j); vv.append(val)
    lb.append(l); ub.append(u); con+=1
# row totals: sum (b0 + 2 b1) over row
for i in range(H):
    ent=[]
    for j in range(W):
        k=i*W+j; ent.append((b0(k),1.0)); ent.append((b1(k),2.0))
    addrow(ent,float(rt[i]),float(rt[i]))
for j in range(W):
    ent=[]
    for i in range(H):
        k=i*W+j; ent.append((b0(k),1.0)); ent.append((b1(k),2.0))
    addrow(ent,float(ct[j]),float(ct[j]))
# measurement constraints: LHS = sum mask*x ; |LHS-reading| <= Mz
Mbig=300.0
for m,mm in enumerate(meas):
    mk=mm['mask']; r=mm['reading']
    ent=[]; ent2=[]
    for k,coef in enumerate(mk):
        if coef==0: continue
        ent.append((b0(k),float(coef))); ent.append((b1(k),2.0*float(coef)))
        ent2.append((b0(k),float(coef))); ent2.append((b1(k),2.0*float(coef)))
    # LHS - M z <= r
    e1=ent+[(zv(m),-Mbig)]; addrow(e1,-np.inf,float(r))
    e2=ent2+[(zv(m),Mbig)]; addrow(e2,float(r),np.inf)
# sum z <= faults
addrow([(zv(m),1.0) for m in range(nm)],-np.inf,float(faults))
A=coo_matrix((vv,(ri,ci)),shape=(con,nv)).tocsc()
c=np.zeros(nv); c[2*N:]=1.0
integ=np.ones(nv); lbv=np.zeros(nv); ubv=np.ones(nv)
lc=LinearConstraint(A,np.array(lb),np.array(ub))
t0=time.time()
res=milp(c,integrality=integ,bounds=Bounds(lbv,ubv),constraints=lc,options={'time_limit':300,'mip_rel_gap':0.0})
print("status",res.status,res.message,"obj",res.fun,"time",time.time()-t0)
if res.x is not None:
    x=np.round(res.x).astype(int)
    grid=[x[b0(k)]+2*x[b1(k)] for k in range(N)]
    print("grid:","".join(map(str,grid)))
    # verify
    assert all(sum(grid[i*W:(i+1)*W])==rt[i] for i in range(H))
    assert all(sum(grid[i*W+j] for i in range(H))==ct[j] for j in range(W))
    bad=[]
    for m,mm in enumerate(meas):
        lhs=sum(a*b for a,b in zip(mm['mask'],grid))
        if lhs!=mm['reading']: bad.append((mm['id'],m,lhs,mm['reading']))
    print("actual violated:",bad)
    zsel=[m for m in range(nm) if x[zv(m)]==1]
    print("z selected:",len(zsel),[meas[m]['id'] for m in zsel])
