import json, numpy as np, itertools, time
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix
o=json.load(open('scratch/54/page11/placement.json'))
n=len(o['placement']); dist=np.array(o['distance'],dtype=float); inter=np.array(o['interaction'],dtype=float)
place=o['placement']; allowed=[[place[i][s] is not None for s in range(n)] for i in range(n)]
print("n",n,"allowed per instrument",[sum(a) for a in allowed],"total",sum(map(sum,allowed)))
# vars: x (n*n), then y for each i<j and s!=t allowed combos
xidx={(i,s):i*n+s for i in range(n) for s in range(n)}
yinfo=[]; yidx={}
for i in range(n):
    for j in range(i+1,n):
        for s in range(n):
            if not allowed[i][s]: continue
            for t in range(n):
                if s==t or not allowed[j][t]: continue
                yidx[(i,j,s,t)]=n*n+len(yinfo)
                yinfo.append((i,j,s,t,inter[i][j]*dist[s][t]))
nv=n*n+len(yinfo)
print("nvars",nv,"yvars",len(yinfo))
rows=[]; cols=[]; vals=[]; lb=[]; ub=[]; r=0
def add(coeffs, lo, hi):
    global r
    for c,v in coeffs:
        if v!=0: rows.append(r); cols.append(c); vals.append(v)
    lb.append(lo); ub.append(hi); r+=1
# assignment rows
for i in range(n): add([(xidx[(i,s)],1) for s in range(n)],1,1)
for s in range(n): add([(xidx[(i,s)],1) for i in range(n)],1,1)
# y linearization
for k,(i,j,s,t,coef) in enumerate(yinfo):
    yi=n*n+k
    # y <= x_i,s
    add([(yi,1),(xidx[(i,s)],-1)],-np.inf,0)
    # y <= x_j,t
    add([(yi,1),(xidx[(j,t)],-1)],-np.inf,0)
    # y >= x_i,s + x_j,t -1 => y - x_i,s - x_j,t >= -1
    add([(yi,1),(xidx[(i,s)],-1),(xidx[(j,t)],-1)],-1,np.inf)
print("constraints",r,"nnz",len(vals))
A=csr_matrix((vals,(rows,cols)),shape=(r,nv))
c=np.zeros(nv)
for i in range(n):
    for s in range(n):
        if allowed[i][s]: c[xidx[(i,s)]]=place[i][s]
for k,(i,j,s,t,coef) in enumerate(yinfo): c[n*n+k]=coef
integrality=np.ones(nv)
lbv=np.zeros(nv); ubv=np.ones(nv)
for i in range(n):
    for s in range(n):
        if not allowed[i][s]: ubv[xidx[(i,s)]]=0
t0=time.time()
res=milp(c=c, constraints=LinearConstraint(A,lb,ub), bounds=Bounds(lbv,ubv), integrality=integrality, options={'time_limit':900,'mip_rel_gap':0, 'disp':True})
print("elapsed",time.time()-t0,"status",res.status,res.message,"fun",res.fun)
if res.x is not None:
    x=np.round(res.x).astype(int)
    assign=[None]*n
    for i in range(n):
        for s in range(n):
            if x[xidx[(i,s)]]: assign[i]=s
    print("assign",assign)
    # verify cost
    cost=sum(place[i][assign[i]] for i in range(n))
    for i in range(n):
        for j in range(i+1,n):
            cost+=inter[i][j]*dist[assign[i]][assign[j]]
    print("verified cost",cost,"fun",res.fun)
    print("ANSWER:",",".join(map(str,assign))+"|"+str(int(round(cost))))
    open('scratch/54/page11_answer.txt','w').write(",".join(map(str,assign))+"|"+str(int(round(cost))))
