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
def affine_best(u,v):
    best=(0,None,None)
    for i,j in itertools.combinations(range(len(u)),2):
        if u[i]==u[j]: continue
        m=(v[j]-v[i])*pow((u[j]-u[i])%p,-1,p)%p
        c=(v[i]-m*u[i])%p
        good=[k for k in range(len(u)) if (m*u[k]+c)%p==v[k]%p]
        if len(good)>best[0]: best=(len(good),(m,c),good)
    return best
def sqrt_mod(a):
    a%=p
    if a==0: return 0
    if pow(a,(p-1)//2,p)!=1: return None
    return pow(a,(p+1)//4,p)
def roots_of(e1,e2):
    disc=(e1*e1-4*e2)%p; r=sqrt_mod(disc)
    if r is None: return None
    inv2=pow(2,-1,p)
    return {((e1+r)*inv2)%p, ((e1-r)*inv2)%p}
for si,s in enumerate(d['streams']):
    cal=s['calibration']; xs=[r[0] for r in cal]; tags=[r[1] for r in cal]; ys=[r[2] for r in cal]; es=[r[3] for r in cal]
    _,Tt,gx=affine_best(xs,tags); _,Tye,gy=affine_best(ys,es)
    mT,cT=Tt; mE,cE=Tye
    print('='*30,'stream',si,'T',Tt,'E',Tye)
    sam=s['samples']
    # decoded roots per sample using inverse export
    root_sets=[]
    for tag,e1,e2 in sam:
        ss=(e1-cE)*pow(mE,-1,p)%p; pr=(e2-cE)*pow(mE,-1,p)%p
        root_sets.append(roots_of(ss,pr))
    # candidate sample arguments from tag
    invT=(pow(mT,-1,p), (-cT)*pow(mT,-1,p)%p)
    arg_maps={
      'tag': lambda t:t,
      'Tinv(tag)': lambda t:(invT[0]*t+invT[1])%p,
      'T(tag)': lambda t:(mT*t+cT)%p,
      'E(tag)': lambda t:(mE*t+cE)%p,
      'Einv(tag)': lambda t:(t-cE)*pow(mE,-1,p)%p,
    }
    bestoverall=(0,None)
    for sub in itertools.combinations(range(13),10):
        # fit P in tag and P in x
        Pt=interp([(tags[i],ys[i]) for i in sub],p)
        Px=interp([(xs[i],ys[i]) for i in sub],p)
        for pname,P in [('Pt',Pt),('Px',Px)]:
            for aname,am in arg_maps.items():
                cnt=0
                for (tag,_,_),rs in zip(sam,root_sets):
                    if rs is None: continue
                    if ev(P,am(tag),p) in rs: cnt+=1
                if cnt>bestoverall[0]:
                    bestoverall=(cnt,(sub,pname,aname))
    print('best sample match',bestoverall)
