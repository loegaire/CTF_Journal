import sys, json, math
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
from fpylll import IntegerMatrix, LLL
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
# true Hmat columns (132x13)
cols=[[H[t][l] for t in ts] for l in range(13)]  # 13 rows of length 132 (profile columns)
Wb,_=rref(cols,q)
E=tr['E'][0]
Krows=[[sum(cols[l][i]*E[l][c] for l in range(13))%q for i in range(132)] for c in range(6)]
Kb,Kpiv=rref(Krows,q)
def lattice_basis(basis,q):
    if not basis: return []
    pivots=[]; used=set()
    for row in basis:
        cand=[j for j,x in enumerate(row) if x%q and all((o[j]%q)==0 for o in basis if o is not row)]
        pivots.append(cand[0]); used.add(cand[0])
    nonpiv=[j for j in range(132) if j not in used]
    return [row[:] for row in basis]+[[q if j==k else 0 for j in range(132)] for k in nonpiv]
def lll(basis,q,limit=8):
    vecs=lattice_basis(basis,q)
    Bm=IntegerMatrix(132,132)
    for i,row in enumerate(vecs):
        for j in range(132): Bm[i,j]=row[j]
    LLL.reduction(Bm)
    out=[]
    for i in range(limit):
        v=[Bm[i,j] for j in range(132)]
        out.append(v)
    return out
shK=lll(Kb,q,limit=4)
for i,v in enumerate(shK):
    print("K short",i,"norm",round(math.sqrt(sum(x*x for x in v)),1),"min/max",min(v),max(v))
    # express v mod q as H c? solve c: use first 13 independent rows of H (in ts order): build 132x13 matrix Hm
Hm=[[H[t][l] for l in range(13)] for t in ts]  # 132x13
# pick 13 rows with invertible 13x13
import itertools, random
def solve_linear(M, y, q):
    n=len(M); A=[M[i][:]+[y[i]%q] for i in range(n)]; 
    for c in range(n):
        p=next((i for i in range(c,n) if A[i][c]%q),None)
        if p is None: return None
        A[c],A[p]=A[p],A[c]; inv=pow(A[c][c],-1,q); A[c]=[(v*inv)%q for v in A[c]]
        for i in range(n):
            if i!=c and A[i][c]%q:
                f=A[i][c]; A[i]=[(A[i][j]-f*A[c][j])%q for j in range(n+1)]
    return [A[i][n] for i in range(n)]
sub=random.Random(0).sample(range(132),13)
Msub=[Hm[i] for i in sub]
sol=solve_linear(Msub,[shK[0][i]%q for i in sub],q)
print("coeff mod q sol?", sol is not None, sol[:6] if sol else None)
if sol:
    # reconstruct full H c mod q and compare with v
    rec=[sum(Msub[0][l]*sol[l] for l in range(13))%q]
    recon=[sum(Hm[i][l]*sol[l] for l in range(13))%q for i in range(132)]
    print("matches v mod q?", recon==[x%q for x in shK[0]])
    # centered coefficients
    c=[x-q if x>q//2 else x for x in sol]
    print("centered coeff:",c)

# check exact H_Z c vs v
c=[46, 22, -21, 20, -98, -36, -14, -28, -23, 48, -7, -24, 7]
exact=[sum(Hm[i][l]*c[l] for l in range(13)) for i in range(132)]
v=shK[0]
print("exact==v?", exact==v)
print("exact mod q (centered) == v?", [((x+q//2)%q)-q//2 for x in exact]==v)
print("max |exact|", max(abs(x) for x in exact), "q/2", q//2)
print("sample exact",exact[:8]); print("sample v",v[:8])
