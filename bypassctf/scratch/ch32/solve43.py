import json
rec=json.load(open('scratch/ch32/page43.json'))
o=rec['observations']; p=o['p']; n=o['positions']; rows=o['rows']
M=[]
for i,j,s in rows:
    r=[0]*(n+1); r[i]=(r[i]+1)%p; r[j]=(r[j]+1)%p; r[n]=s%p
    M.append(r)
m=len(M); r=0; piv=[]
for c in range(n):
    pv=next((i for i in range(r,m) if M[i][c]%p),None)
    if pv is None: continue
    M[r],M[pv]=M[pv],M[r]
    inv=pow(M[r][c],-1,p); M[r]=[(v*inv)%p for v in M[r]]
    for i in range(m):
        if i!=r and M[i][c]%p:
            f=M[i][c]; M[i]=[(M[i][j]-f*M[r][j])%p for j in range(n+1)]
    piv.append(c); r+=1
x=[0]*n
for i,c in enumerate(piv): x[c]=M[i][n]
ok=all((x[i]+x[j])%p==s%p for i,j,s in rows)
print('x',x,'verify',ok)
open('scratch/ch32/result43.txt','w').write(json.dumps(x,separators=(',',':')))
