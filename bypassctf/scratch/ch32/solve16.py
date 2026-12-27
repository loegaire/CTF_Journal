import json, random
rec=json.load(open('scratch/ch32/page16.json'))
o=rec['observations']; p=o['p']; rows=o['rows']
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
def evalc(c,x):
    v=0
    for a in reversed(c): v=(v*x+a)%p
    return v
def evald(c,x):
    v=0
    for k in range(len(c)-1,0,-1): v=(v*x+k*c[k])%p
    return v
def check(P,Q,x):
    q=evalc(Q,x); px=evalc(P,x); dp=evald(P,x); dq=evald(Q,x)
    if q==0: return None
    invq=pow(q,-1,p)
    val=px*invq%p
    der=(dp*q-px*dq)%p*invq%p*invq%p
    return val,der
random.seed(0)
for trial in range(5000):
    sub=random.sample(range(len(rows)),8)
    A=[]; b=[]
    for i in sub:
        x,y,dy=rows[i]
        # unknown p0..p4,q1..q3 (8)
        row=[pow(x,k,p) for k in range(5)]+[(-y*pow(x,k,p))%p for k in range(1,4)]
        A.append(row); b.append(y%p)
    sol=solfl(A,b,p)
    if sol is None: continue
    P=sol[:5]; Q=[1]+sol[5:]
    good=[]
    badflag=False
    for i,(x,y,dy) in enumerate(rows):
        r=check(P,Q,x)
        if r is not None and r[0]==y%p and r[1]==dy%p: good.append(i)
    if len(good)==16:
        print('trial',trial,'good',good,'P',P,'Q',Q)
        out=[P,Q]
        open('scratch/ch32/result16.txt','w').write(json.dumps(out,separators=(',',':')))
        break
else: print('not found')
