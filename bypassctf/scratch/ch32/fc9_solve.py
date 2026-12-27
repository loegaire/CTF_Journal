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
def pmul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]=(r[i+j]+x*y)%p
    return r
def psub(a,b):
    n=max(len(a),len(b)); return [((a[i] if i<len(a) else 0)-(b[i] if i<len(b) else 0))%p for i in range(n)]
def pscale(a,s): return [(x*s)%p for x in a]
def poly_sqrt(V,deg):
    # V degree <=2*deg, find D degree<=deg with D^2=V; leading coeff sqrt chosen
    # trim V to 2*deg+1
    V=V+[0]*(2*deg+1-len(V))
    lead=V[2*deg]%p
    if lead==0: raise ValueError('zero leading coeff')
    # sqrt lead
    r=None
    # p=3 mod 4
    if pow(lead,(p-1)//2,p)!=1: raise ValueError('lead nonsquare')
    r=pow(lead,(p+1)//4,p)
    D=[0]*(deg+1); D[deg]=r
    for k in range(deg-1,-1,-1):
        # coeff at deg+k: sum_{i+j=deg+k} D[i]*D[j]
        s=0
        for i in range(deg+1):
            j=deg+k-i
            if 0<=j<=deg and not (i==deg and j==k) and not (i==k and j==deg):
                s=(s+D[i]*D[j])%p
        # 2*D[deg]*D[k] + s = V[deg+k]
        D[k]=(V[deg+k]-s)*pow((2*D[deg])%p,-1,p)%p
    # verify
    sq=pmul(D,D)
    if sq+[0]*(len(V)-len(sq)) != V[:len(sq)]+V[len(sq):]:
        pass
    ok=all((sq[i] if i<len(sq) else 0)==V[i] for i in range(2*deg+1))
    return D,ok
random.seed(1)
results=[]
for si,s in enumerate(d['streams']):
    cal=s['calibration']; ys=[r[2] for r in cal]; es=[r[3] for r in cal]
    ng,Tye,gy=affine_best(ys,es); m,c=Tye; invm=pow(m,-1,p)
    sam=s['samples']; tags=[r[0] for r in sam]
    sums=[(e1-c)*invm%p for t,e1,e2 in sam]
    prods=[(e2-c)*invm%p for t,e1,e2 in sam]
    print('='*30,'stream',si,'E',Tye)
    # RANSAC S degree<=9
    S=None; goodsS=None
    for trial in range(20000):
        sub=random.sample(range(len(sam)),10)
        if len(set(tags[i] for i in sub))<10: continue
        co=interp([(tags[i],sums[i]) for i in sub],p)
        if co is None: continue
        good=[i for i in range(len(sam)) if ev(co,tags[i],p)==sums[i]%p]
        if len(good)>=37:
            S=co; goodsS=good; print('S found trial',trial,'deg',len(S)-1,'good',len(good),'bad',[i for i in range(len(sam)) if i not in good]); break
    # RANSAC T degree<=18
    Pprod=None; goodsP=None
    for trial in range(200000):
        sub=random.sample(range(len(sam)),19)
        if len(set(tags[i] for i in sub))<19: continue
        co=interp([(tags[i],prods[i]) for i in sub],p)
        if co is None: continue
        good=[i for i in range(len(sam)) if ev(co,tags[i],p)==prods[i]%p]
        if len(good)>=37:
            Pprod=co; goodsP=good; print('Prod found trial',trial,'deg',len(Pprod)-1,'good',len(good),'bad',[i for i in range(len(sam)) if i not in good]); break
    print('S',S)
    print('Prod',Pprod)
    if S is None or Pprod is None: continue
    # V = S^2 - 4*Prod
    S2=pmul(S,S)
    V=psub(S2, pscale(Pprod,4))
    while len(V)>19 and V[-1]%p==0: V.pop()
    print('V deg',len(V)-1)
    D,ok=poly_sqrt(V,9)
    print('sqrt ok',ok,'D',D)
    inv2=pow(2,-1,p)
    S10=S+[0]*(10-len(S))
    P=poly_add= [((S10[i]+D[i])*inv2)%p for i in range(10)]
    Q=[((S10[i]-D[i])*inv2)%p for i in range(10)]
    print('P',P)
    print('Q',Q)
    print('verify sum',[(P[i]+Q[i])%p for i in range(10)]==S10[:10])
    print('verify prod',pmul(P,Q))
    results.append({'stream':si,'E':Tye,'S':S,'Tprod':Pprod,'P':P,'Q':Q,'bad':[i for i in range(len(sam)) if i not in goodsS]})
json.dump(results,open('scratch/ch32/fc9_result.json','w'),indent=1)
