import json
rec=json.load(open('scratch/ch32/page13.json'))
o=rec['observations']; p=o['p']; probes=o['probes']
def det_inv(A):
    n=len(A); M=[row[:]+[1 if i==j else 0 for j in range(n)] for i,row in enumerate(A)]
    det=1
    for c in range(n):
        piv=next((i for i in range(c,n) if M[i][c]%p),None)
        if piv is None: return 0,None
        if piv!=c: M[c],M[piv]=M[piv],M[c]; det=(-det)%p
        pv=M[c][c]%p; det=det*pv%p
        inv=pow(pv,-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(2*n)]
    return det,[row[n:] for row in M]
rows=[]; rhs=[]
for M,d in probes:
    det,Minv=det_inv(M)
    assert det!=0
    # adj(M) = det * M^{-1}; adj(M)_{j,i}=det*Minv[j][i]
    # coefficient of X[i][j] is adj(M)_{j,i}? verify by trace(adj(M) X)=sum_i,j adj(M)_{i,j} X_{j,i}
    # so coeff for X[a][b] (a=row,b=col) is adj(M)_{b,a} = det*Minv[b][a]
    coeff=[det*Minv[j][i]%p for i in range(4) for j in range(4)]
    rows.append(coeff); rhs.append((d-det)%p)
# gauss overdetermined
m=len(rows); n=16
A=[rows[i]+[rhs[i]] for i in range(m)]
r=0; piv=[]
for c in range(n):
    pv=next((i for i in range(r,m) if A[i][c]%p),None)
    if pv is None: continue
    A[r],A[pv]=A[pv],A[r]
    inv=pow(A[r][c],-1,p); A[r]=[(v*inv)%p for v in A[r]]
    for i in range(m):
        if i!=r and A[i][c]%p:
            f=A[i][c]; A[i]=[(A[i][j]-f*A[r][j])%p for j in range(n+1)]
    piv.append(c); r+=1
# check consistency
for i in range(r,m):
    if all(A[i][j]%p==0 for j in range(n)) and A[i][n]%p!=0:
        print('INCONSISTENT row',i); break
else:
    print('consistent, rank',r)
X=[0]*n
for i,c in enumerate(piv): X[c]=A[i][n]
print('X',X)
# verify all probes with determinant
def det(A):
    return det_inv(A)[0]
ok=True
for M,d in probes:
    MX=[[(M[i][j]+X[i*4+j])%p for j in range(4)] for i in range(4)]
    if det(MX)!=d%p: ok=False; print('mismatch',d,det(MX))
print('all verify',ok)
# rank check
Xm=[X[i*4:(i+1)*4] for i in range(4)]
print('rank1?', all(all((Xm[i][j]*Xm[0][0]-Xm[i][0]*Xm[0][j])%p==0 for j in range(4)) for i in range(4)))
open('scratch/ch32/result13.txt','w').write(json.dumps(X,separators=(',',':')))
