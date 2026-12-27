import json
rec=json.load(open('scratch/ch32/page31.json'))
o=rec['observations']; p=o['p']; n=9
A=[[v%p for v in r] for r in o['rows']]; b=[v%p for v in o['right']]
M=[A[i][:]+[b[i]] for i in range(n)]
for c in range(n):
    pv=next((i for i in range(c,n) if M[i][c]%p),None); assert pv is not None
    M[c],M[pv]=M[pv],M[c]
    inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
    for i in range(n):
        if i!=c and M[i][c]%p:
            f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
x=[M[i][n] for i in range(n)]
print('x',x,'verify',all(sum(A[i][j]*x[j] for j in range(n))%p==b[i] for i in range(n)))
open('scratch/ch32/result31.txt','w').write(json.dumps(x,separators=(',',':')))
