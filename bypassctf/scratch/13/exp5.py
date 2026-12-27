import sys, json, math, time
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
from fpylll import IntegerMatrix, LLL, BKZ
d=json.load(open('syn.json')); tr=json.load(open('syn_truth.json'))
H=tr['H']; q,rows=d['captures'][0]
rows=sorted(rows,key=lambda r:r[0]); ts=[r[0] for r in rows]
A=[[r[2][k] for k in range(38)] for r in rows]; G=[r[1] for r in rows]; B=[[r[3][k] for k in range(6)] for r in rows]
Ap=[[(A[i][k]*pow(G[i],-1,q))%q for k in range(38)] for i in range(132)]
Bp=[[(B[i][k]*pow(G[i],-1,q))%q for k in range(6)] for i in range(132)]
def rref(M,q):
    M=[row[:] for row in M]; n=len(M); m=len(M[0]); r=0; piv=[]
    for c in range(m):
        p=next((i for i in range(r,n) if M[i][c]%q),None)
        if p is None: continue
        M[r],M[p]=M[p],M[r]; inv=pow(M[r][c],-1,q); M[r]=[(v*inv)%q for v in M[r]]
        for i in range(n):
            if i!=r and M[i][c]%q:
                f=M[i][c]; M[i]=[(a-f*b)%q for a,b in zip(M[i],M[r])]
        piv.append(c); r+=1
    return M[:r], piv
Vrows=[[Ap[i][k] for i in range(132)] for k in range(38)]+[[Bp[i][c] for i in range(132)] for c in range(6)]
Vb,Vpiv=rref(Vrows,q)
def lattice_basis(basis,q):
    pivots=[]; used=set()
    for row in basis:
        cand=[j for j,x in enumerate(row) if x%q and all((o[j]%q)==0 for o in basis if o is not row)]
        pivots.append(cand[0]); used.add(cand[0])
    nonpiv=[j for j in range(132) if j not in used]
    return [row[:] for row in basis]+[[q if j==k else 0 for j in range(132)] for k in nonpiv]
vecs=lattice_basis(Vb,q)
Bm=IntegerMatrix(132,132)
for i,row in enumerate(vecs):
    for j in range(132): Bm[i,j]=row[j]
t0=time.time(); LLL.reduction(Bm); print("LLL done",round(time.time()-t0,1),"s")
norms=[sum(x*x for x in [Bm[i,j] for j in range(132)]) for i in range(12)]
print("LLL norms",[round(math.sqrt(n),1) for n in norms])
for bs in (10,20,30):
    t0=time.time()
    try:
        BKZ.reduction(Bm, BKZ.Param(block_size=bs, max_loops=2))
    except Exception as e: print("bkz err",e)
    norms=[sum(x*x for x in [Bm[i,j] for j in range(132)]) for i in range(12)]
    print("BKZ",bs,"time",round(time.time()-t0,1),"norms",[round(math.sqrt(n),1) for n in norms])
    if min(norms)<3000: break
