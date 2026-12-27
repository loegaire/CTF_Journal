import json, itertools, random
d=json.load(open('artifacts/extracted/32_Salt_Lake_Cipher_solved.json'))
p=65539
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
def ev(c,x,p):
    v=0
    for a in reversed(c): v=(v*x+a)%p
    return v
random.seed(0)
for si,s in enumerate(d['streams']):
    cal=s['calibration']; xs=[r[0] for r in cal]
    print('='*30,'stream',si)
    for col,name in [(1,'tag'),(2,'y'),(3,'export')]:
        ys=[r[col] for r in cal]
        res=[]
        for deg in range(0,10):
            k=deg+1; best=0; bestgood=None
            for trial in range(3000):
                sub=tuple(sorted(random.sample(range(13),k)))
                c=interp([(xs[i],ys[i]) for i in sub],p)
                if c is None: continue
                good=[i for i in range(13) if ev(c,xs[i],p)==ys[i]%p]
                if len(good)>best: best=len(good); bestgood=good
            res.append((deg,best,bestgood))
        print(name,res)
