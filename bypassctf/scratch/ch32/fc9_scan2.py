import json, random, itertools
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
    cal=s['calibration']; xs=[r[0] for r in cal]; tags=[r[1] for r in cal]; ys=[r[2] for r in cal]; es=[r[3] for r in cal]
    print('='*30,'stream',si)
    # affine fit tag ~ x
    # pick pairs with distinct x
    best=(0,None,None)
    for i,j in itertools.combinations(range(13),2):
        if xs[i]==xs[j]: continue
        a=(tags[j]-tags[i])*pow((xs[j]-xs[i])%p,-1,p)%p
        b=(tags[i]-a*xs[i])%p
        good=[k for k in range(13) if (a*xs[k]+b)%p==tags[k]%p]
        if len(good)>best[0]: best=(len(good),(a,b),good)
    print('affine tag~x best',best)
    # check y vs tag, export vs tag, export vs y polynomial degree fits
    for (u,v,uname,vname) in [(tags,ys,'tag','y'),(tags,es,'tag','export'),(ys,es,'y','export'),(xs,ys,'x','y'),(xs,es,'x','export')]:
        out=[]
        for deg in range(0,10):
            k=deg+1; mx=0; mg=None
            for trial in range(1500):
                sub=tuple(sorted(random.sample(range(13),k)))
                c=interp([(u[i],v[i]) for i in sub],p)
                if c is None: continue
                good=[i for i in range(13) if ev(c,u[i],p)==v[i]%p]
                if len(good)>mx: mx=len(good); mg=good
            out.append((deg,mx))
        print(uname,'->',vname,'best matches by deg',out)
