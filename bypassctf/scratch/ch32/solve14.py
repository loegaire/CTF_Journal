import json, random
rec=json.load(open('scratch/ch32/page14.json'))
o=rec['observations']; p=o['p']; d=o['d']; rows=o['rows']
def mul(A,B):
    a,b=A; c,e=B
    return ((a*c+d*b*e)%p,(a*e+b*c)%p)
def add(A,B): return ((A[0]+B[0])%p,(A[1]+B[1])%p)
def powext(A,k):
    r=(1,0)
    for _ in range(k): r=mul(r,A)
    return r
def solfl(A,b,p):
    n=len(A); M=[A[i][:]+[b[i]%p] for i in range(n)]
    for c in range(n):
        pv=next((i for i in range(c,n) if M[i][c]%p),None)
        if pv is None: return None
        M[c],M[pv]=M[pv],M[c]
        inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def build(sub):
    A=[]; b=[]
    for idx in sub:
        x,y=rows[idx]
        pows=[powext(x,k) for k in range(7)]
        # unknowns u0..u6,v0..v6
        rowc=[0]*14; roww=[0]*14
        for k,(A0,B0) in enumerate(pows):
            # (A0,B0)*(u,v) = (A0 u + d B0 v, A0 v + B0 u)
            rowc[k]=(rowc[k]+A0)%p; rowc[7+k]=(rowc[7+k]+d*B0)%p
            roww[k]=(roww[k]+B0)%p; roww[7+k]=(roww[7+k]+A0)%p
        A.append(rowc); b.append(y[0]%p)
        A.append(roww); b.append(y[1]%p)
    return A,b
def evalpoly(coeffs,x):
    # coeffs list of pairs
    res=(0,0)
    for c in reversed(coeffs):
        res=add(mul(res,x),c)
    return res
random.seed(0)
found=False
for trial in range(5000):
    sub=random.sample(range(len(rows)),7)
    A,b=build(sub)
    sol=solfl(A,b,p)
    if sol is None: continue
    coeffs=[(sol[k],sol[7+k]) for k in range(7)]
    good=[i for i,(x,y) in enumerate(rows) if evalpoly(coeffs,x)==(y[0]%p,y[1]%p)]
    if len(good)==14:
        print('trial',trial,'good',good,'coeffs',coeffs)
        out=[[c[0],c[1]] for c in coeffs]
        open('scratch/ch32/result14.txt','w').write(json.dumps(out,separators=(',',':')))
        found=True; break
print('done',found)
