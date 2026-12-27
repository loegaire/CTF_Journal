import json, itertools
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
def affine_good(u,v):
    best=(0,None,None)
    for i,j in itertools.combinations(range(len(u)),2):
        if u[i]==u[j]: continue
        m=(v[j]-v[i])*pow((u[j]-u[i])%p,-1,p)%p
        c=(v[i]-m*u[i])%p
        good=[k for k in range(len(u)) if (m*u[k]+c)%p==v[k]%p]
        if len(good)>best[0]: best=(len(good),(m,c),good)
    return best
for si,s in enumerate(d['streams']):
    cal=s['calibration']; xs=[r[0] for r in cal]; tags=[r[1] for r in cal]; ys=[r[2] for r in cal]; es=[r[3] for r in cal]
    print('='*30,'stream',si)
    _,Tt,gx=affine_good(xs,tags)
    _,Tye,gy=affine_good(ys,es)
    common=sorted(set(gx)&set(gy))
    print('x->tag good',gx,'y->export good',gy,'common',common)
    # interpolate P(tag)=y using common
    P_t=interp([(tags[i],ys[i]) for i in common],p)
    P_x=interp([(xs[i],ys[i]) for i in common],p)
    print('P_t',P_t)
    print('P_x',P_x)
    # slope/intercept of export
    m,c=Tye
    print('export map',m,c)
    # sample analysis
    sam=s['samples']
    ss=[(m and (e1-c)*pow(m,-1,p)%p, (e2-c)*pow(m,-1,p)%p) for t,e1,e2 in sam]
    # check discriminant square fraction
    qr=sum(pow((a*a-4*b)%p,(p-1)//2,p)==1 for a,b in ss)
    print('sample inverse-export pairs; discr QR',qr,'of',len(ss))
    # check roots vs P_t(tag), P_x(x)
    match_t=0;match_x=0; root_ok=0
    for (t,e1,e2),(a,b) in zip(sam,ss):
        disc=(a*a-4*b)%p
        if pow(disc,(p-1)//2,p)==1:
            # find roots brute force? p 65539, find sqrt via tonelli
            root_ok+=1
        pt=ev(P_t,t,p)
        if pt==a or pt==b: match_t+=1
    print('sum/product matches P(tag):',match_t,'rootable',root_ok)
    print('first 5 samples decoded',sam[:5])
