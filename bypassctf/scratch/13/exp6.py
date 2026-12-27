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
Hm=[[H[t][l] for l in range(13)] for t in ts]
Wb,_=rref([[Hm[i][l] for i in range(132)] for l in range(13)],q)
E=tr['E'][0]
Krows=[[sum(Hm[i][l]*E[l][c] for l in range(13))%q for i in range(132)] for c in range(6)]
Kb,Kpiv=rref(Krows,q)
def lattice_basis(basis,q):
    pivots=[]; used=set()
    for row in basis:
        cand=[j for j,x in enumerate(row) if x%q and all((o[j]%q)==0 for o in basis if o is not row)]
        pivots.append(cand[0]); used.add(cand[0])
    np=[j for j in range(132) if j not in used]
    return [row[:] for row in basis]+[[q if j==k else 0 for j in range(132)] for k in np]
vecs=lattice_basis(Kb,q)
Bm=IntegerMatrix(132,132)
for i,row in enumerate(vecs):
    for j in range(132): Bm[i,j]=row[j]
LLL.reduction(Bm)
# collect first 20 short vectors; check if they lie in Q-span of profile columns (i.e., H_Z c over Q)
from fractions import Fraction
Hcols=[[Hm[i][l] for i in range(132)] for l in range(13)]
# check rank of span of short vectors + profile columns (mod q) and compare
def rank_mod(M,q):
    M=[row[:] for row in M]; n=len(M); m=len(M[0]); r=0
    for c in range(m):
        p=next((i for i in range(r,n) if M[i][c]%q),None)
        if p is None: continue
        M[r],M[p]=M[p],M[r]; inv=pow(M[r][c],-1,q); M[r]=[(v*inv)%q for v in M[r]]
        for i in range(n):
            if i!=r and M[i][c]%q:
                f=M[i][c]; M[i]=[(a-f*b)%q for a,b in zip(M[i],M[r])]
        r+=1
    return r
for k in (6,10,13,20,30,50):
    S=[[Bm[i,j]%q for j in range(132)] for i in range(k)]
    print("first",k,"short vecs: rank",rank_mod(S,q), "rank with W",rank_mod(S+Wb,q))
# take first 13's span and LLL in rank-13 basis? need a basis of their Q-span (use sympy? no). Use mod q: if rank=13, they span W; then do integer LLL on the 13 vectors as rows (they're small)
S13=[[Bm[i,j] for j in range(132)] for i in range(13)]
Mr=IntegerMatrix(13,132)
for i in range(13):
    for j in range(132): Mr[i,j]=S13[i][j]
LLL.reduction(Mr)
norms=[round(math.sqrt(sum(Mr[i,j]**2 for j in range(132))),1) for i in range(13)]
print("LLL on 13 short combos -> norms",norms)
# compare with true profile col norms
print("true profile norms",[round(math.sqrt(sum(Hm[i][l]**2 for i in range(132))),1) for l in range(13)])
# check rank of these 13 mod q vs W
print("rank of reduced13 + W", rank_mod([[Mr[i,j]%q for j in range(132)] for i in range(13)]+Wb,q))
