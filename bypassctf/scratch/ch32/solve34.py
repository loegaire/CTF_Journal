import json
rec=json.load(open('scratch/ch32/page34.json'))
o=rec['observations']; p=o['p']; h=[v%p for v in o['h']]; y=[v%p for v in o['y']]; n=len(h)
M=[]
for i in range(n):
    row=[h[(i-j)%n] for j in range(n)]+[y[i]]
    M.append(row)
for c in range(n):
    pv=next((i for i in range(c,n) if M[i][c]%p),None); assert pv is not None, c
    M[c],M[pv]=M[pv],M[c]
    inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
    for i in range(n):
        if i!=c and M[i][c]%p:
            f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
m=[M[i][n] for i in range(n)]
print('m',m)
print('verify',all(sum(h[(i-j)%n]*m[j] for j in range(n))%p==y[i] for i in range(n)))
open('scratch/ch32/result34.txt','w').write(json.dumps(m,separators=(',',':')))
