import json
rec=json.load(open('scratch/ch32/page21.json'))
o=rec['observations']; p=o['p']; n=6
A=o['A']; B=o['B']; U=o['U']; V=o['V']
def invmat(M):
    n=len(M); W=[row[:]+[1 if i==j else 0 for j in range(n)] for i,row in enumerate(M)]
    for c in range(n):
        pv=next((i for i in range(c,n) if W[i][c]%p),None); assert pv is not None
        W[c],W[pv]=W[pv],W[c]
        inv=pow(W[c][c],-1,p); W[c]=[(v*inv)%p for v in W[c]]
        for i in range(n):
            if i!=c and W[i][c]%p:
                f=W[i][c]; W[i]=[(W[i][j]-f*W[c][j])%p for j in range(2*n)]
    return [row[n:] for row in W]
def mm(X,Y): return [[sum(X[i][k]*Y[k][j] for k in range(n))%p for j in range(n)] for i in range(n)]
X=mm(mm(invmat(A),U),invmat(B))
print('verify U',mm(mm(A,X),B)==U)
print('verify V',mm(mm(B,X),A)==V)
flat=[X[i][j] for i in range(n) for j in range(n)]
open('scratch/ch32/result21.txt','w').write(json.dumps(flat,separators=(',',':')))
print('X',X)
