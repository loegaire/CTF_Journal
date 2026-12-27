import json
rec=json.load(open('scratch/ch32/page41.json'))
o=rec['observations']; p=o['p']; n=5
A=[[x%p for x in r] for r in o['A']]; out=[x%p for x in o['output']]
def mm(X,Y): return [[sum(X[i][k]*Y[k][j] for k in range(len(Y)))%p for j in range(len(Y[0]))] for i in range(len(X))]
def T(X): return [list(r) for r in zip(*X)]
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
D=mm(A,T(A))
Di=invmat(D)
print('D invertible',Di is not None)
v=[sum(Di[i][j]*out[j] for j in range(n))%p for i in range(n)]
print('v',v)
Dv=[sum(D[i][j]*v[j] for j in range(n))%p for i in range(n)]
print('Dv==out',Dv==out)
q=sum(v[i]*Dv[i] for i in range(n))%p
print('q',q)
open('scratch/ch32/result41.txt','w').write(json.dumps(v+[q],separators=(',',':')))
