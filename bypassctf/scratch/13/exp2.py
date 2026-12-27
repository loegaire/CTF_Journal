import sys, json, math
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
from fpylll import IntegerMatrix, LLL
d=json.load(open('syn.json')); tr=json.load(open('syn_truth.json'))
H=tr['H']; q,rows=d['captures'][0]
def rref_basis(M,q):
    M=[row[:] for row in M]; n=len(M); m=len(M[0]); r=0; piv=[]
    for c in range(m):
        p=None
        for i in range(r,n):
            if M[i][c]%q: p=i; break
        if p is None: continue
        M[r],M[p]=M[p],M[r]; inv=pow(M[r][c],-1,q); M[r]=[(v*inv)%q for v in M[r]]
        for i in range(n):
            if i!=r and M[i][c]%q:
                f=M[i][c]; M[i]=[(a-f*b)%q for a,b in zip(M[i],M[r])]
        piv.append(c); r+=1
        if r==n: break
    return M[:r], piv
A=[[r[2][k] for k in range(38)] for r in rows]
G=[r[1] for r in rows]; B=[[r[3][k] for k in range(6)] for r in rows]
ts=[r[0] for r in rows]
Ap=[[(A[i][k]*pow(G[i],-1,q))%q for k in range(38)] for i in range(132)]
Bp=[[(B[i][k]*pow(G[i],-1,q))%q for k in range(6)] for i in range(132)]
Vrows=[[Ap[i][k] for i in range(132)] for k in range(38)] + [[Bp[i][c] for i in range(132)] for c in range(6)]
Vb,Vpiv=rref_basis(Vrows,q)
print("dim V'",len(Vb))
Hmat=[H[t] for t in ts]
Wrows=[[Hmat[i][l] for i in range(132)] for l in range(13)]
Wb,Wpiv=rref_basis(Wrows,q)
print("dim W",len(Wb))
comb,cpiv=rref_basis(Vb+Wb,q)
print("dim(V+W)",len(comb),"intersection dim",len(Vb)+len(Wb)-len(comb))
def lattice_short(basis,q,limit=8):
    n=132
    pivset=[row.index(1) if 1 in row else None for row in basis]
    # find pivots robustly: first nonzero index that is unique
    pivots=[]
    used=set()
    for row in basis:
        for j,x in enumerate(row):
            if x%q and j not in used:
                # need the actual pivot: first nonzero after previous pivot; RREF rows have zeros at other pivots
                break
        # compute pivot as index where row is 1 and all other basis rows have 0
        cand=[j for j,x in enumerate(row) if x%q and all((other[j]%q)==0 for other in basis if other is not row)]
        piv=cand[0]
        pivots.append(piv); used.add(piv)
    nonpiv=[j for j in range(n) if j not in set(pivots)]
    vecs=[row[:] for row in basis]+[[q if j==k else 0 for j in range(n)] for k in nonpiv]
    assert len(vecs)==n, (len(vecs),n)
    Bm=IntegerMatrix(n,n)
    for i,row in enumerate(vecs):
        for j in range(n): Bm[i,j]=row[j]
    LLL.reduction(Bm)
    out=[]
    for i in range(limit):
        v=[Bm[i,j] for j in range(n)]
        out.append((sum(x*x for x in v), v))
    return out
for name,(basis,pivs) in [("U=V+W",(comb,cpiv)),("V",(Vb,Vpiv))]:
    sh=lattice_short(basis,q)
    print(name,"LLL short norms:",[round(math.sqrt(n),1) for n,_ in sh[:8]])
shU=lattice_short(comb,q,limit=20)
rows13=[v for _,v in shU[:13]]
rb,rp=rref_basis(rows13,q)
print("dim span first13 LLL rows",len(rb))
cc,_=rref_basis(rows13+Wb,q)
print("dim(span13+W)",len(cc),"intersect",13+13-len(cc))
