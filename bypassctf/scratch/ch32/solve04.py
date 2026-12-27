import json, random, itertools
rec=json.load(open('scratch/ch32/page04.json'))
p=rec['observations']['p']; rows=rec['observations']['rows']
def solve_sq(A,b,p):
    n=len(A); M=[[A[i][j]%p for j in range(n)]+[b[i]%p] for i in range(n)]
    for c in range(n):
        piv=next((i for i in range(c,n) if M[i][c]%p),None)
        if piv is None: return None
        M[c],M[piv]=M[piv],M[c]
        inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def row_eqs(x,y,dy,p):
    # degree 11
    e1=[pow(x,k,p) for k in range(12)]; 
    e2=[(k*pow(x,k-1,p))%p if k>=1 else 0 for k in range(12)]
    return e1,e2
def evalp(c,x,p):
    v=0
    for a in reversed(c): v=(v*x+a)%p
    return v
def evald(c,x,p):
    v=0
    for k in range(len(c)-1,0,-1): v=(v*x + k*c[k])%p
    return v
random.seed(0)
idxall=list(range(len(rows)))
for trial in range(2000):
    sub=random.sample(idxall,6)
    A=[]; b=[]
    for i in sub:
        x,y,dy=rows[i]
        e1,e2=row_eqs(x,y,dy,p); A.append(e1); b.append(y); A.append(e2); b.append(dy)
    c=solve_sq(A,b,p)
    if c is None: continue
    good=[i for i,(x,y,dy) in enumerate(rows) if evalp(c,x,p)==y%p and evald(c,x,p)==dy%p]
    if len(good)==10 and len(rows)-len(good)==3:
        print('trial',trial,'good',good,'coef',c)
        open('scratch/ch32/result04.txt','w').write(json.dumps(c,separators=(',',':')))
        break
else:
    print('not found')
