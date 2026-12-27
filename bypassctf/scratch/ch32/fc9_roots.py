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
polys={'t':[], 'x':[]}
exportmaps=[]
for si,s in enumerate(d['streams']):
    cal=s['calibration']; xs=[r[0] for r in cal]; tags=[r[1] for r in cal]; ys=[r[2] for r in cal]; es=[r[3] for r in cal]
    _,Tt,gx=affine_good(xs,tags); _,Tye,gy=affine_good(ys,es)
    common=sorted(set(gx)&set(gy))
    polys['t'].append(interp([(tags[i],ys[i]) for i in common],p))
    polys['x'].append(interp([(xs[i],ys[i]) for i in common],p))
    exportmaps.append(Tye)
    print('stream',si,'common',common,'exportmap',Tye)
# try match sample roots vs polys
for si,s in enumerate(d['streams']):
    m,c=exportmaps[si]
    sam=s['samples']
    cnt_t=[0,0]; cnt_x=[0,0]
    cnt_cross=[]
    for tag,esum,eprod in sam:
        # inverse export
        ssum=(esum-c)*pow(m,-1,p)%p
        sprod=(eprod-c)*pow(m,-1,p)%p
        disc=(ssum*ssum-4*sprod)%p
        r=sqrt_mod(disc)
        if r is None:
            cnt_cross.append(None); continue
        roots={((ssum+r)*pow(2,-1,p)%p),((ssum-r)*pow(2,-1,p)%p)}
        # compare with P_t[0](tag), P_t[1](tag)
        for k,which in enumerate(['t','x']):
            arg=tag
            if which=='t':
                vals=[ev(polys['t'][j],tag,p) for j in range(2)]
            else:
                vals=[ev(polys['x'][j],tag,p) for j in range(2)]
            cnt=sum(v in roots for v in vals)
            if which=='t': cnt_t_local=cnt
        match0=ev(polys['t'][0],tag,p) in roots
        match1=ev(polys['t'][1],tag,p) in roots
        cnt_cross.append((match0,match1,roots,ssum,sprod,tag))
    print('stream',si,'samples root match P_t0',sum(1 for x in cnt_cross if x and x[0]),'P_t1',sum(1 for x in cnt_cross if x and x[1]),'none',sum(1 for x in cnt_cross if x is None))
    print('first 3',cnt_cross[:3])
