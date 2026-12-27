import json
rec=json.load(open('scratch/ch32/page44.json'))
o=rec['observations']; p=o['p']; n=6
A=o['A']; B=o['B']; D=o['D']
def mm(X,Y): return [[sum(X[i][k]*Y[k][j] for k in range(n))%p for j in range(n)] for i in range(n)]
AB=mm(A,B)
R=[[(D[i][j]-AB[i][j])%p for j in range(n)] for i in range(n)]
print('R',R)
assert R[0][0]%p!=0
u=[R[i][0]*pow(R[0][0],-1,p)%p for i in range(n)]
v=[R[0][j] for j in range(n)]
print('u',u,'v',v)
ok=all(R[i][j]==u[i]*v[j]%p for i in range(n) for j in range(n))
print('rank1 verify',ok,'u0',u[0])
out=[u,v]
open('scratch/ch32/result44.txt','w').write(json.dumps(out,separators=(',',':')))
