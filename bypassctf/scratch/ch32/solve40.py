import json
rec=json.load(open('scratch/ch32/page40.json'))
o=rec['observations']; p=o['p']; n=5; N=25
A=o['A']; B=o['B']; C=o['C']
M=[[0]*(N+1) for _ in range(N)]
for i in range(n):
    for j in range(n):
        row=i*n+j
        for k in range(n):
            M[row][k*n+j]=(M[row][k*n+j]+A[i][k])%p
            M[row][i*n+k]=(M[row][i*n+k]+B[k][j])%p
        M[row][N]=C[i][j]%p
for c in range(N):
    pv=next((i for i in range(c,N) if M[i][c]%p),None); assert pv is not None,c
    M[c],M[pv]=M[pv],M[c]
    inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
    for i in range(N):
        if i!=c and M[i][c]%p:
            f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(N+1)]
x=[M[i][N] for i in range(N)]
X=[x[i*n:(i+1)*n] for i in range(n)]
def mm(a,b): return [[sum(a[i][k]*b[k][j] for k in range(n))%p for j in range(n)] for i in range(n)]
AX=mm(A,X); XB=mm(X,B)
print('verify',[[(AX[i][j]+XB[i][j])%p for j in range(n)] for i in range(n)]==[[c%p for c in r] for r in C])
print('X',X)
open('scratch/ch32/result40.txt','w').write(json.dumps(x,separators=(',',':')))
