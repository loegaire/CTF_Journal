import sys,json,time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib, nonogram18
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import milp, LinearConstraint, Bounds

byseq=lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
state=json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
cs=lib.parse(lib.decrypt(byseq,18,'\n'.join(state['17']).encode(),b'PI'))
d=json.loads(cs[0][1]['damaged-clues.json']); N=24
rows,cols=nonogram18.make_state(d)
rows=[sorted(r) for r in rows]; cols=[sorted(c) for c in cols]
row_off=[]; col_off=[]; tot=0
for r in rows: row_off.append(tot); tot+=len(r)
for c in cols: col_off.append(tot); tot+=len(c)
nv=tot
print("nvars",nv,flush=True)
# build constraints
ri=[]; ci=[]; vv=[]; lb=[]; ub=[]; con=0
def add(entries, l, u):
    global con
    for (var,val) in entries:
        ri.append(con); ci.append(var); vv.append(val)
    lb.append(l); ub.append(u); con+=1
# one-of rows
for i in range(N):
    add([(row_off[i]+k,1.0) for k in range(len(rows[i]))],1.0,1.0)
for j in range(N):
    add([(col_off[j]+k,1.0) for k in range(len(cols[j]))],1.0,1.0)
print("oneof done",con,flush=True)
# cell consistency: row i bit j - col j bit i = 0
for i in range(N):
    base=row_off[i]; pats=rows[i]
    # precompute lists per bit
    bitlists=[[] for _ in range(N)]
    for k,p in enumerate(pats):
        for j in range(N):
            if (p>>j)&1: bitlists[j].append(base+k)
    for j in range(N):
        ent=[(v,1.0) for v in bitlists[j]]
        basec=col_off[j]; cpats=cols[j]
        for k,p in enumerate(cpats):
            if (p>>i)&1: ent.append((basec+k,-1.0))
        add(ent,0.0,0.0)
print("cells done",con,flush=True)
# quadrant counts
quads=d['quadrants']; qcoord=[(0,12,0,12),(0,12,12,24),(12,24,0,12),(12,24,12,24)]
for q,(r0,r1,c0,c1) in enumerate(qcoord):
    ent=[]
    for i in range(r0,r1):
        base=row_off[i]
        for k,p in enumerate(rows[i]):
            cnt=bin(p & (((1<<c1)-1)^((1<<c0)-1))).count('1')
            if cnt: ent.append((base+k,float(cnt)))
    add(ent,float(quads[q]),float(quads[q]))
print("quads done",con,flush=True)
# diagonals
dg=d['diagonals']
ent=[]
for i in range(N):
    base=row_off[i]
    for k,p in enumerate(rows[i]):
        if (p>>i)&1: ent.append((base+k,1.0))
add(ent,float(dg[0]),float(dg[0]))
ent=[]
for i in range(N):
    base=row_off[i]
    for k,p in enumerate(rows[i]):
        if (p>>(N-1-i))&1: ent.append((base+k,1.0))
add(ent,float(dg[1]),float(dg[1]))
print("diag done",con,flush=True)
A=coo_matrix((vv,(ri,ci)),shape=(con,nv)).tocsc()
print("A shape",A.shape,"nnz",A.nnz,flush=True)
c=np.zeros(nv)
integ=np.ones(nv)
lbv=np.zeros(nv); ubv=np.ones(nv)
lc=LinearConstraint(A,np.array(lb),np.array(ub))
t0=time.time()
res=milp(c, integrality=integ, bounds=Bounds(lbv,ubv), constraints=lc, options={'time_limit':600,'mip_rel_gap':0.0})
print("status",res.status,res.message,"time",time.time()-t0,flush=True)
if res.x is not None:
    x=np.round(res.x).astype(int)
    # extract board
    board=[[0]*N for _ in range(N)]
    for i in range(N):
        base=row_off[i]; sel=None
        for k in range(len(rows[i])):
            if x[base+k]==1: sel=rows[i][k]
        # check exactly one
        cnt=sum(x[base+k] for k in range(len(rows[i])))
        if cnt!=1: print("row",i,"sel count",cnt)
        for j in range(N): board[i][j]=(sel>>j)&1
    s="".join(str(board[i][j]) for i in range(N) for j in range(N))
    print("board len",len(s))
    print(s)
    # verify col patterns and quadrants/diags
    ok=True
    for j in range(N):
        colmask=sum(board[i][j]<<i for i in range(N))
        if colmask not in cols[j]: ok=False; print("col mismatch",j)
    print("col ok",ok)
    for q,(r0,r1,c0,c1) in enumerate(qcoord):
        cnt=sum(board[i][j] for i in range(r0,r1) for j in range(c0,c1))
        print("q",q,cnt,quads[q])
    print("diag",sum(board[i][i] for i in range(N)),sum(board[i][N-1-i] for i in range(N)))
    open('/home/thinh/ctf/bypassctf/scratch/16/tools/nonogram18_board.txt','w').write(s)
