import json, random
rec=json.load(open('scratch/ch32/page24.json'))
o=rec['observations']; p=o['p']; rows=o['rows']; anchor=o['B_anchor']
xs=[r[0] for r in rows]; c2=[r[1] for r in rows]; c3=[r[2] for r in rows]
def interp(pts,p):
    n=len(pts); M=[[pow(x,k,p) for k in range(n)]+[y%p] for x,y in pts]
    for c in range(n):
        pv=next((i for i in range(c,n) if M[i][c]%p),None)
        if pv is None: return None
        M[c],M[pv]=M[pv],M[c]
        inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def ev(coef,x,p):
    v=0
    for c in reversed(coef): v=(v*x+c)%p
    return v
A=interp(list(zip(xs[:8],c2[:8])),p)
def solfl(M,b,p):
    n=len(M); W=[M[i][:]+[b[i]%p] for i in range(n)]
    for c in range(n):
        pv=next((i for i in range(c,n) if W[i][c]%p),None)
        if pv is None: return None
        W[c],W[pv]=W[pv],W[c]
        inv=pow(W[c][c],-1,p); W[c]=[(v*inv)%p for v in W[c]]
        for i in range(n):
            if i!=c and W[i][c]%p:
                f=W[i][c]; W[i]=[(W[i][j]-f*W[c][j])%p for j in range(n+1)]
    return [W[i][n] for i in range(n)]
random.seed(1)
best=0; bestinfo=None
for trial in range(5000):
    sub=random.sample(range(len(rows)),9)
    M=[]; b=[]
    for i in sub:
        x=xs[i]; ax=ev(A,x,p)
        M.append([ax%p]+[pow(x,k,p) for k in range(8)]); b.append(c3[i]%p)
    sol=solfl(M,b,p)
    if sol is None: continue
    k=sol[0]; B=sol[1:]
    good=[i for i in range(len(rows)) if (ev(B,xs[i],p)+k*ev(A,xs[i],p))%p==c3[i]%p]
    if len(good)>best:
        best=len(good); bestinfo=(k,B,good)
        print('best',best,'k',k,'B4',B[4],'anchor',anchor)
    if len(good)>=18:
        print('FOUND candidate',k,B,good,'B4==anchor',B[4]==anchor[1])
print('final best',best,bestinfo)
