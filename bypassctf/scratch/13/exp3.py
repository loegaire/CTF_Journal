import sys, json, math
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
from fpylll import IntegerMatrix, LLL
d=json.load(open('syn.json')); tr=json.load(open('syn_truth.json'))
H=tr['H']; q,rows=d['captures'][0]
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
def intersection(B1,p1,B2,p2,q):
    # nullspace of stacked? Intersection of rowspaces: solve
    # Use: intersection basis = rows of B1 in rowspace B2? compute via kernel of [B1 | -B2]?
    # simpler: rowspace(B1) ∩ rowspace(B2) = (rowspace(B1)^perp + rowspace(B2)^perp)^perp
    def nullsp(B,q):
        m=len(B); n=len(B[0]); R=[row[:] for row in B]; piv=[]; r=0
        for c in range(n):
            p=next((i for i in range(r,m) if R[i][c]%q),None)
            if p is None: continue
            R[r],R[p]=R[p],R[r]; inv=pow(R[r][c],-1,q); R[r]=[(v*inv)%q for v in R[r]]
            for i in range(m):
                if i!=r and R[i][c]%q:
                    f=R[i][c]; R[i]=[(a-f*b)%q for a,b in zip(R[i],R[r])]
            piv.append(c); r+=1
            if r==m: break
        free=[c for c in range(n) if c not in piv]
        basis=[]
        for fc in free:
            v=[0]*n; v[fc]=1
            for i,pc in enumerate(piv): v[pc]=(-R[i][fc])%q
            basis.append(v)
        return basis
    S=nullsp(B1,q)+nullsp(B2,q)  # perp of intersection
    I,piv=rref(nullsp(S,q),q)
    return I
A=[[r[2][k] for k in range(38)] for r in rows]; G=[r[1] for r in rows]; B=[[r[3][k] for k in range(6)] for r in rows]; ts=[r[0] for r in rows]
Ap=[[(A[i][k]*pow(G[i],-1,q))%q for k in range(38)] for i in range(132)]
Bp=[[(B[i][k]*pow(G[i],-1,q))%q for k in range(6)] for i in range(132)]
Vrows=[[Ap[i][k] for i in range(132)] for k in range(38)]+[[Bp[i][c] for i in range(132)] for c in range(6)]
Vb,Vpiv=rref(Vrows,q)
Hm=[H[t] for t in ts]
Wb,Wpiv=rref([[Hm[i][l] for i in range(132)] for l in range(13)],q)
I=intersection(Vb,Vpiv,Wb,Wpiv,q)
print("dim V",len(Vb),"dim W",len(Wb),"dim intersection",len(I))
# verify K equals span(H E cols)
E=tr['E'][0]
Krows=[[sum(Hm[i][l]*E[l][c] for l in range(13))%q for i in range(132)] for c in range(6)]
Kb,_=rref(Krows,q); print("dim K(H E)",len(Kb), "K subset V?", len(rref(Vb+Kb,q)[0])==len(Vb), "K subset W?", len(rref(Wb+Kb,q)[0])==len(Wb))
def short(basis,q,limit=6):
    pivots=[]; used=set()
    for row in basis:
        cand=[j for j,x in enumerate(row) if x%q and all((o[j]%q)==0 for o in basis if o is not row)]
        pivots.append(cand[0]); used.add(cand[0])
    nonpiv=[j for j in range(132) if j not in used]
    vecs=[row[:] for row in basis]+[[q if j==k else 0 for j in range(132)] for k in nonpiv]
    Bm=IntegerMatrix(132,132)
    for i,row in enumerate(vecs):
        for j in range(132): Bm[i,j]=row[j]
    LLL.reduction(Bm)
    out=[]
    for i in range(limit):
        v=[Bm[i,j] for j in range(132)]; out.append(round(math.sqrt(sum(x*x for x in v)),1))
    return out
print("short norms of K=W∩V lattice:", short(I,q))
print("short norms of V lattice:", short(Vb,q))
print("short norms of W lattice:", short(Wb,q))
