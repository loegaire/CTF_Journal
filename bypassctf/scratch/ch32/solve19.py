import json
rec=json.load(open('scratch/ch32/page19.json'))
o=rec['observations']; p=o['p']; M=o['M']; evs=o['eigenvalues']
n=6
# modular sqrt for p=257 (p=1 mod 4): Tonelli-Shanks
def modsqrt(a,p):
    a%=p
    if a==0: return 0
    if pow(a,(p-1)//2,p)!=1: return None
    # brute force p small
    for r in range(p):
        if r*r%p==a: return r
    return None
fvals=[]
for lam in evs:
    r=modsqrt(lam,p)
    assert r is not None,(lam,)
    rr=min(r,p-r)
    fvals.append((lam,rr))
    print('eig',lam,'sqrt',r,'min',rr)
# Lagrange interpolation polynomial coefficients mod p
def poly_mul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]=(r[i+j]+x*y)%p
    return r
def poly_add(a,b):
    n=max(len(a),len(b)); r=[0]*n
    for i in range(n): r[i]=((a[i] if i<len(a) else 0)+(b[i] if i<len(b) else 0))%p
    return r
coef=[0]
for i,(xi,yi) in enumerate(fvals):
    num=[1]
    den=1
    for j,(xj,_) in enumerate(fvals):
        if i==j: continue
        num=poly_mul(num,[(-xj)%p,1])
        den=den*((xi-xj)%p)%p
    scale=yi*pow(den,-1,p)%p
    coef=poly_add(coef,[(c*scale)%p for c in num])
print('poly',coef)
# eval poly at M
def mm(A,B):
    return [[sum(A[i][k]*B[k][j] for k in range(n))%p for j in range(n)] for i in range(n)]
def madd(A,B): return [[(A[i][j]+B[i][j])%p for j in range(n)] for i in range(n)]
def mscale(A,s): return [[(A[i][j]*s)%p for j in range(n)] for i in range(n)]
I=[[1 if i==j else 0 for j in range(n)] for i in range(n)]
S=[[0]*n for _ in range(n)]
Pw=I
for c in coef:
    S=madd(S,mscale(Pw,c))
    Pw=mm(Pw,M)
S2=mm(S,S)
print('S^2==M',S2==M)
print('commutes',mm(S,M)==mm(M,S))
print('S',S)
flat=[S[i][j] for i in range(n) for j in range(n)]
open('scratch/ch32/result19.txt','w').write(json.dumps(flat,separators=(',',':')))
