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
Polys=[]; EMaps=[]
for si,s in enumerate(d['streams']):
    cal=s['calibration']; xs=[r[0] for r in cal]; tags=[r[1] for r in cal]; ys=[r[2] for r in cal]; es=[r[3] for r in cal]
    _,Tt,gx=affine_good(xs,tags); _,Tye,gy=affine_good(ys,es)
    common=sorted(set(gx)&set(gy))
    Polys.append(interp([(tags[i],ys[i]) for i in common],p))
    EMaps.append(Tye)
    print('stream',si,'P_t',Polys[-1],'E',Tye)
# For each sample, test candidate root sets:
for si,s in enumerate(d['streams']):
    m,c=EMaps[si]; invm=pow(m,-1,p)
    print('==== stream',si)
    stats={}
    for tag,e1,e2 in s['samples']:
        variants={
          'invE_both': roots_of((e1-c)*invm%p,(e2-c)*invm%p),
          'raw': roots_of(e1,e2),
          'invE_sum_raw_prod': roots_of((e1-c)*invm%p,e2),
          'raw_sum_invE_prod': roots_of(e1,(e2-c)*invm%p),
        }
        for name,roots in variants.items():
            if roots is None: continue
            # check if P(tag) in roots
            pt=ev(Polys[si],tag,p)
            if pt in roots: stats[name+'_Ptag']=stats.get(name+'_Ptag',0)+1
            # check E(P(tag)) in roots
            if (m*pt+c)%p in roots: stats[name+'_EPtag']=stats.get(name+'_EPtag',0)+1
            # check other stream P
            po=ev(Polys[1-si],tag,p)
            if po in roots: stats[name+'_Pother']=stats.get(name+'_Pother',0)+1
    print(stats)
