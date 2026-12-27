import json
rec=json.load(open('scratch/ch32/page08.json'))
p=rec['observations']['p']; A=rec['observations']['A']; B=rec['observations']['B']; C=rec['observations']['C']
n=4; N=16
M=[[0]*(N+1) for _ in range(N)]
# unknown x[r][c] index r*4+c
# (A X)[r][c] = sum_k A[r][k] X[k][c]
# (X B)[r][c] = sum_k X[r][k] B[k][c]
for r in range(n):
    for c in range(n):
        row=r*n+c
        for k in range(n):
            M[row][k*n+c]=(M[row][k*n+c]+A[r][k])%p
            M[row][r*n+k]=(M[row][r*n+k]-B[k][c])%p
        M[row][N]=C[r][c]%p
# gauss
for c in range(N):
    piv=next((i for i in range(c,N) if M[i][c]%p),None)
    assert piv is not None, c
    M[c],M[piv]=M[piv],M[c]
    inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
    for i in range(N):
        if i!=c and M[i][c]%p:
            f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(N+1)]
x=[M[i][N] for i in range(N)]
# verify
def mm(X,Y): return [[sum(X[i][k]*Y[k][j] for k in range(n))%p for j in range(n)] for i in range(n)]
X=[x[i*n:(i+1)*n] for i in range(n)]
AX=mm(A,X); XB=mm(X,B)
print('verify',[[ (AX[i][j]-XB[i][j])%p for j in range(n)] for i in range(n)]==[[c%p for c in row] for row in C])
print('X',X)
open('scratch/ch32/result08.txt','w').write(json.dumps(x,separators=(',',':')))
