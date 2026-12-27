import json
rec=json.load(open('scratch/ch32/page28.json'))
o=rec['observations']; p=o['p']; n=6
A=o['A']; B=o['B']; C=o['C']; D=o['D']
def rank(M):
    M=[r[:] for r in M]; r=0
    for c in range(n):
        pv=next((i for i in range(r,n) if M[i][c]%p),None)
        if pv is None: continue
        M[r],M[pv]=M[pv],M[r]
        inv=pow(M[r][c],-1,p); M[r]=[(v*inv)%p for v in M[r]]
        for i in range(n):
            if i!=r and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[r][j])%p for j in range(n)]
        r+=1
    return r
def invmat(M):
    n=len(M); W=[row[:]+[1 if i==j else 0 for j in range(n)] for i,row in enumerate(M)]
    for c in range(n):
        pv=next((i for i in range(c,n) if W[i][c]%p),None)
        if pv is None: return None
        W[c],W[pv]=W[pv],W[c]
        inv=pow(W[c][c],-1,p); W[c]=[(v*inv)%p for v in W[c]]
        for i in range(n):
            if i!=c and W[i][c]%p:
                f=W[i][c]; W[i]=[(W[i][j]-f*W[c][j])%p for j in range(2*n)]
    return [row[n:] for row in W]
def mm(X,Y): return [[sum(X[i][k]*Y[k][j] for k in range(n))%p for j in range(n)] for i in range(n)]
print('rank A',rank(A),'rank C',rank(C))
if rank(C)==6:
    X=mm(invmat(C),D)
    Bp=mm(mm(A,X),A)
    diffs=[(i,j,Bp[i][j],B[i][j]) for i in range(n) for j in range(n) if Bp[i][j]!=B[i][j]%p]
    print('diffs',len(diffs),diffs)
    if len(diffs)==7:
        flat=[X[i][j] for i in range(n) for j in range(n)]
        open('scratch/ch32/result28.txt','w').write(json.dumps(flat,separators=(',',':')))
        print('X',X)
