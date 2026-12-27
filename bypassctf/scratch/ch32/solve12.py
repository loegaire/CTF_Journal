import json
rec=json.load(open('scratch/ch32/page12.json'))
o=rec['observations']; p=o['p']
L=[[x%p for x in r] for r in o['left']]; R=[[x%p for x in r] for r in o['right']]
n=len(L[0])
def rref(rows,n):
    M=[r[:] for r in rows]; m=len(M); piv=[]; row=0
    for c in range(n):
        pv=next((i for i in range(row,m) if M[i][c]%p),None)
        if pv is None: continue
        M[row],M[pv]=M[pv],M[row]
        inv=pow(M[row][c],-1,p); M[row]=[(v*inv)%p for v in M[row]]
        for i in range(m):
            if i!=row and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[row][j])%p for j in range(n)]
        piv.append(c); row+=1
        if row==m: break
    return [M[i] for i in range(row)], piv
LA,pivA=rref(L,n); RB,pivB=rref(R,n)
print('ranks',len(LA),len(RB),'n',n)
rA=len(LA); rB=len(RB)
M=[row[:] for row in LA]+[[(-v)%p for v in row] for row in RB]
# nullspace of M^T: M^T is n x m; solve M^T z = 0
m=len(M)
MT=[[M[j][i] for j in range(m)] for i in range(n)]
# rref on MT rows (n rows, m cols)
def nullspace(rows, ncols):
    A=[r[:] for r in rows]; nr=len(A); piv=[]; rr=0
    for c in range(ncols):
        pv=next((i for i in range(rr,nr) if A[i][c]%p),None)
        if pv is None: continue
        A[rr],A[pv]=A[pv],A[rr]
        inv=pow(A[rr][c],-1,p); A[rr]=[(v*inv)%p for v in A[rr]]
        for i in range(nr):
            if i!=rr and A[i][c]%p:
                f=A[i][c]; A[i]=[(A[i][j]-f*A[rr][j])%p for j in range(ncols)]
        piv.append(c); rr+=1
        if rr==nr: break
    free=[c for c in range(ncols) if c not in piv]
    basis=[]
    for f in free:
        z=[0]*ncols; z[f]=1
        for i,c in enumerate(piv): z[c]=(-A[i][f])%p
        basis.append(z)
    return basis
ns=nullspace(MT,m)
print('dim intersection',len(ns))
vecs=[]
for z in ns:
    x=[sum(z[i]*LA[i][j] for i in range(rA))%p for j in range(n)]
    vecs.append(x)
basis,pivs=rref(vecs,n)
print('basis dim',len(basis),'pivots',pivs)
for row in basis: print(row)
open('scratch/ch32/result12.txt','w').write(json.dumps(basis,separators=(',',':')))
