import json
rec=json.load(open('scratch/ch32/page36.json'))
o=rec['observations']; p=o['p']; states=[[v%p for v in s] for s in o['states']]; d=len(states[0])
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
def mm(X,Y): return [[sum(X[i][k]*Y[k][j] for k in range(len(Y)))%p for j in range(len(Y[0]))] for i in range(len(X))]
# columns V = [v0..v_{d-1}], Next = [v1..v_d]
V=[[states[t][i] for t in range(d)] for i in range(d)]
Nx=[[states[t+1][i] for t in range(d)] for i in range(d)]
M=mm(Nx,invmat(V))
print('M',M)
# verify all
ok=all([sum(M[i][j]*states[t][j] for j in range(d))%p for i in range(d)]==states[t+1] for t in range(len(states)-1))
print('verify',ok)
flat=[M[i][j] for i in range(d) for j in range(d)]
open('scratch/ch32/result36.txt','w').write(json.dumps(flat,separators=(',',':')))
