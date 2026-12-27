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
def maxdeg9(u,v):
    best=(0,None,None)
    for sub in itertools.combinations(range(len(u)),10):
        c=interp([(u[i],v[i]) for i in sub],p)
        if c is None: continue
        good=[i for i in range(len(u)) if ev(c,u[i],p)==v[i]%p]
        if len(good)>best[0]: best=(len(good),c,good)
    return best
for si,s in enumerate(d['streams']):
    cal=s['calibration']; cols=[[r[k] for r in cal] for k in range(4)]
    xs,tags,ys,es=cols
    _,Tt,gx=affine_best(xs,tags); _,Tye,gy=affine_best(ys,es)
    mT,cT=Tt; mE,cE=Tye
    tags_rep=[tags[i] if i in gx else (mT*xs[i]+cT)%p for i in range(13)]
    xs_rep=[xs[i] if i in gx else (tags[i]-cT)*pow(mT,-1,p)%p for i in range(13)]
    ys_from_e=[(es[i]-cE)*pow(mE,-1,p)%p for i in range(13)]
    es_from_y=[(mE*ys[i]+cE)%p for i in range(13)]
    print('='*30,'stream',si,'gx',gx,'gy',gy)
    tests={
      'tag_orig->y':(tags,ys),
      'tag_rep->y':(tags_rep,ys),
      'tag_rep->y_from_export':(tags_rep,ys_from_e),
      'x_orig->y':(xs,ys),
      'x_rep->y':(xs_rep,ys),
      'x_rep->y_from_export':(xs_rep,ys_from_e),
      'tag_rep->export':(tags_rep,es),
    }
    for name,(u,v) in tests.items():
        best=maxdeg9(u,v)
        print(name,'max good',best[0],'good',best[2])
