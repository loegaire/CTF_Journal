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
def affine_best(u,v):
    best=(0,None,None)
    for i,j in itertools.combinations(range(len(u)),2):
        if u[i]==u[j]: continue
        m=(v[j]-v[i])*pow((u[j]-u[i])%p,-1,p)%p
        c=(v[i]-m*u[i])%p
        good=[k for k in range(len(u)) if (m*u[k]+c)%p==v[k]%p]
        if len(good)>best[0]: best=(len(good),(m,c),good)
    return best
for si,s in enumerate(d['streams']):
    cal=s['calibration']; ys=[r[2] for r in cal]; es=[r[3] for r in cal]
    _,Tye,_=affine_best(ys,es); m,c=Tye; invm=pow(m,-1,p)
    sam=s['samples']; tags=[r[0] for r in sam]
    sums=[(e1-c)*invm%p for t,e1,e2 in sam]
    prods=[(e2-c)*invm%p for t,e1,e2 in sam]
    print('='*30,'stream',si)
    for name,vals in [('sum',sums),('prod',prods)]:
        for deg in [9,10,18]:
            # try first deg+1 points and random subsets
            found=None
            for trial in range(2000):
                sub=random.sample(range(len(sam)),deg+1)
                if len(set(tags[i] for i in sub))<deg+1: continue
                coef=interp([(tags[i],vals[i]) for i in sub],p)
                if coef is None: continue
                good=[i for i in range(len(sam)) if ev(coef,tags[i],p)==vals[i]%p]
                if found is None or len(good)>found[0]: found=(len(good),good,coef)
                if len(good)>=len(sam)-3: break
            print(name,'deg',deg,'best good',found[0] if found else None,'of',len(sam), found[1] if found and found[0]>deg+2 else '')
