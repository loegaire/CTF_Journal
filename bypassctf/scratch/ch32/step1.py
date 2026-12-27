import json, hashlib, hmac, struct, itertools, sys
P=257
d=json.load(open('artifacts/files/32_Salt_Lake_Cipher.json'))

def solve_linear(Acoef, b, p):
    # rows augmented; return one solution of A x = b mod p and nullspace basis
    m=len(Acoef); n=len(Acoef[0])
    M=[[ (Acoef[i][j]%p) for j in range(n)] + [b[i]%p] for i in range(m)]
    pivots=[]; r=0
    for c in range(n):
        piv=None
        for i in range(r,m):
            if M[i][c]%p: piv=i; break
        if piv is None: continue
        M[r],M[piv]=M[piv],M[r]
        inv=pow(M[r][c],-1,p)
        M[r]=[(v*inv)%p for v in M[r]]
        for i in range(m):
            if i!=r and M[i][c]%p:
                f=M[i][c]
                M[i]=[(M[i][j]-f*M[r][j])%p for j in range(n+1)]
        pivots.append(c); r+=1
        if r==m: break
    # check inconsistency
    for i in range(r,m):
        if all(M[i][j]%p==0 for j in range(n)) and M[i][n]%p!=0:
            return None, None
    free=[c for c in range(n) if c not in pivots]
    # particular: free=0
    x=[0]*n
    for i,c in enumerate(pivots):
        x[c]=M[i][n]%p
    basis=[]
    for f in free:
        v=[0]*n; v[f]=1
        for i,c in enumerate(pivots):
            v[c]=(-M[i][f])%p
        basis.append(v)
    return x,basis

def eqs_for_pair(A,B):
    # B S = S A => for each r,c: sum_k B[r][k] S[k][c] - sum_k S[r][k] A[k][c] = 0
    rows=[]
    for r in range(3):
        for c in range(3):
            row=[0]*9
            for k in range(3):
                row[k*3+c]=(row[k*3+c]+B[r][k])%P
            for k in range(3):
                row[r*3+k]=(row[r*3+k]-A[k][c])%P
            rows.append(row)
    return rows

def matmul(A,B):
    return [[sum(A[i][k]*B[k][j] for k in range(3))%P for j in range(3)] for i in range(3)]
def matinv(A):
    # 3x3 mod p via gauss
    M=[row[:]+[1 if i==j else 0 for j in range(3)] for i,row in enumerate(A)]
    for c in range(3):
        piv=next((i for i in range(c,3) if M[i][c]%P),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]
        inv=pow(M[c][c],-1,P); M[c]=[(v*inv)%P for v in M[c]]
        for i in range(3):
            if i!=c and M[i][c]%P:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%P for j in range(6)]
    return [row[3:] for row in M]
def conj(S,A):
    Si=matinv(S)
    if Si is None: return None
    return matmul(matmul(S,A),Si)

obs=d['first_experiment']['observations']
pairs=obs['pairs']
print('pairs',len(pairs))
for sub in itertools.combinations(range(len(pairs)),5):
    rows=[]
    for i in sub:
        A,B=pairs[i]
        rows+=eqs_for_pair(A,B)
    # homogeneous: find nullspace; add constraint S[0][0]=1 by affine solve: use equations + x0=1
    Ac=rows+[[1,0,0,0,0,0,0,0,0]]
    b=[0]*len(rows)+[1]
    x,basis=solve_linear(Ac,b,P)
    if x is None: continue
    # if basis nonempty, solution space affine; enumerate? test x + combos of basis for small nullity
    cands=[x]
    if basis:
        print('sub',sub,'nullity',len(basis))
        # try all combos if tiny
        import itertools as it
        if len(basis)<=2:
            for coef in it.product(range(P), repeat=len(basis)):
                v=[(x[j]+sum(coef[k]*basis[k][j] for k in range(len(basis))))%P for j in range(9)]
                cands.append(v)
        else:
            continue
    for v in cands:
        S=[v[0:3],v[3:6],v[6:9]]
        if matinv(S) is None: continue
        sat=[]
        for i,(A,B) in enumerate(pairs):
            if conj(S,A)==B: sat.append(i)
        if len(sat)==5:
            print('FOUND sub',sub,'sat',sat,'S',v)
            print('canonical json:',json.dumps(v,separators=(',',':')))
            open('scratch/ch32/result01.txt','w').write(json.dumps(v,separators=(',',':')))
            sys.exit(0)
print('not found')
