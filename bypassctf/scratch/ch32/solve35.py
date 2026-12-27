import json
rec=json.load(open('scratch/ch32/page35.json'))
o=rec['observations']; p=o['p']; m=[v%p for v in o['moments']]; r=o['support_size']
n=len(m)
def solvefl(A,b,p):
    N=len(A); M=[A[i][:]+[b[i]%p] for i in range(N)]
    for c in range(N):
        pv=next((i for i in range(c,N) if M[i][c]%p),None)
        if pv is None: return None
        M[c],M[pv]=M[pv],M[c]
        inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(N):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(N+1)]
    return [M[i][N] for i in range(N)]
# recurrence m[k+r] + sum_{i=0}^{r-1} a_i m[k+i]=0 for k=0..r-1? need r equations; use k=0..(len(m)-r-1) which is 7 for len14,r7
A=[]; b=[]
for k in range(n-r):
    A.append([m[k+i] for i in range(r)]); b.append((-m[k+r])%p)
a=solvefl(A,b,p)
print('recurrence coeffs a0..a6',a)
# characteristic polynomial q(t)=t^7 + a6 t^6+...+a0 -> coeffs ascending [a0..a6,1]
q=a+[1]
def ev(coef,x):
    v=0
    for c in reversed(coef): v=(v*x+c)%p
    return v
roots=[x for x in range(p) if ev(q,x)==0]
print('roots',roots,'count',len(roots))
# weights: Vandermonde using first r moments: sum_j w_j x_j^k = m_k for k=0..r-1
V=[[pow(x,k,p) for x in roots] for k in range(r)]
w=solvefl(V,m[:r],p)
print('weights',w)
# verify all moments
ok=all(sum(w[j]*pow(roots[j],k,p) for j in range(r))%p==m[k] for k in range(n))
print('verify',ok)
pairs=sorted([[roots[j],w[j]] for j in range(r)])
print('pairs',pairs)
if ok and len(roots)==r:
    open('scratch/ch32/result35.txt','w').write(json.dumps(pairs,separators=(',',':')))
