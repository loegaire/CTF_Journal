import json, itertools, random, math
d=json.load(open('scratch/archive/folio12.json'))
c=d['cryptograms'][1]; obs={o['name']:o['json'] for o in c['observations']}
bench=obs['bench.json']; mir=obs['mirrors.json']
print('bench keys',list(bench.keys()),'mir keys',list(mir.keys()))
tests=bench['register_tests']; tam=bench['tag_calibration']; lo,hi=bench['prime_interval']
def is_prime(n):
    if n<2: return False
    for q in range(2,int(n**0.5)+1):
        if n%q==0: return False
    return True
cands=[]
for p in range(lo,hi+1):
    if not is_prime(p): continue
    good=sum(1 for a,b,cc,r in tests if (a*b+cc-r)%p==0)
    if good>=16: cands.append((good,p))
print('modulus candidates',sorted(cands,reverse=True))
p=sorted(cands,reverse=True)[0][1]
print('chosen p',p,'matches',sum(1 for a,b,cc,r in tests if (a*b+cc-r)%p==0),'of',len(tests))
# tag calibration affine tag = gain*x + bias
best=(0,None,None)
for i,j in itertools.combinations(range(len(tam)),2):
    x1,t1=tam[i]; x2,t2=tam[j]
    if (x2-x1)%p==0: continue
    g=(t2-t1)*pow((x2-x1)%p,-1,p)%p
    if g==0: continue
    b=(t1-g*x1)%p
    good=[k for k,(x,t) in enumerate(tam) if (g*x+b)%p==t%p]
    if len(good)>best[0]: best=(len(good),(g,b),good)
print('tag affine best',best)
g,b=best[1]
# also check inverse direction for sanity
best2=(0,None,None)
for i,j in itertools.combinations(range(len(tam)),2):
    t1,x1=tam[i]; t2,x2=tam[j]
    if (t2-t1)%p==0: continue
    g2=(x2-x1)*pow((t2-t1)%p,-1,p)%p
    if g2==0: continue
    b2=(x1-g2*t1)%p
    good=[k for k,(x,t) in enumerate(tam) if (g2*t+b2)%p==x%p]
    if len(good)>best2[0]: best2=(len(good),(g2,b2),good)
print('inverse affine best',best2)
# rows
rows=mir['rows']; deg=mir['degree']; print('rows',len(rows),'deg',deg,'corrupt',mir['corrupted_pairs'])
inv_g=pow(g,-1,p)
xs=[(r['tag']-b)*inv_g%p for r in rows]
pairs=[[v%p for v in r['pair']] for r in rows]
sums=[(a+bb)%p for a,bb in pairs]; prods=[(a*bb)%p for a,bb in pairs]
def interp(pts,p):
    n=len(pts); M=[[pow(x,k,p) for k in range(n)]+[y%p] for x,y in pts]
    for col in range(n):
        pv=next((i for i in range(col,n) if M[i][col]%p),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,p); M[col]=[(v*inv)%p for v in M[col]]
        for i in range(n):
            if i!=col and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def ev(coef,x,p):
    v=0
    for a in reversed(coef): v=(v*x+a)%p
    return v
def pmul(a,b):
    rr=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): rr[i+j]=(rr[i+j]+x*y)%p
    return rr
def psub(a,b):
    n=max(len(a),len(b)); return [((a[i] if i<len(a) else 0)-(b[i] if i<len(b) else 0))%p for i in range(n)]
def pscale(a,s): return [(v*s)%p for v in a]
def sqrtmod(a):
    a%=p
    if a==0: return 0
    if pow(a,(p-1)//2,p)!=1: return None
    if p%4==3: return pow(a,(p+1)//4,p)
    q=p-1; s=0
    while q%2==0: q//=2; s+=1
    z=next(x for x in range(2,p) if pow(x,(p-1)//2,p)==p-1)
    m=s; cc=pow(z,q,p); t=pow(a,q,p); r=pow(a,(q+1)//2,p)
    while t!=1:
        i=0; tt=t
        while tt!=1: tt=tt*tt%p; i+=1
        bb=pow(cc,1<<(m-i-1),p); m=i; cc=bb*bb%p; t=t*cc%p; r=r*bb%p
    return r
def poly_sqrt(V,deg):
    V=V+[0]*(2*deg+1-len(V)); lead=V[2*deg]%p
    r=sqrtmod(lead)
    if r is None: return None,False
    D=[0]*(deg+1); D[deg]=r
    for k in range(deg-1,-1,-1):
        s=0
        for i in range(deg+1):
            j=deg+k-i
            if 0<=j<=deg and not (i==deg and j==k) and not (i==k and j==deg): s=(s+D[i]*D[j])%p
        D[k]=(V[deg+k]-s)*pow((2*D[deg])%p,-1,p)%p
    sq=pmul(D,D)
    return D,all((sq[i] if i<len(sq) else 0)==V[i] for i in range(2*deg+1))
random.seed(0)
target_good=len(rows)-mir['corrupted_pairs']
S=None; goods=None
for trial in range(5000):
    sub=random.sample(range(len(rows)),deg+1)
    if len(set(xs[i] for i in sub))<deg+1: continue
    co=interp([(xs[i],sums[i]) for i in sub],p)
    if co is None: continue
    good=[i for i in range(len(rows)) if ev(co,xs[i],p)==sums[i]]
    if len(good)==target_good: S=co; goods=good; print('S found',trial,'good',len(good)); break
T=None
for trial in range(200000):
    sub=random.sample(range(len(rows)),2*deg+1)
    if len(set(xs[i] for i in sub))<2*deg+1: continue
    co=interp([(xs[i],prods[i]) for i in sub],p)
    if co is None: continue
    good=[i for i in range(len(rows)) if ev(co,xs[i],p)==prods[i]]
    if len(good)==target_good: T=co; print('T found',trial,'good',len(good),'same',set(good)==set(goods)); break
print('S',S); print('T',T)
if S and T:
    V=psub(pmul(S,S),pscale(T,4))
    while len(V)>2*deg+1 and V[-1]==0: V.pop()
    D,ok=poly_sqrt(V,deg); print('sqrt ok',ok,'D',D)
    inv2=pow(2,-1,p); S9=S+[0]*(deg+1-len(S))
    P=[((S9[i]+D[i])*inv2)%p for i in range(deg+1)]
    Q=[((S9[i]-D[i])*inv2)%p for i in range(deg+1)]
    print('P',P,'Q',Q,'leaddiff',P[-1]!=Q[-1])
    # bad rows check
    def rowok(i):
        vals=sorted([ev(P,xs[i],p),ev(Q,xs[i],p)])
        return vals==sorted(pairs[i])
    bad=[i for i in range(len(rows)) if not rowok(i)]
    print('bad count',len(bad),'xs',[xs[i] for i in bad])
    smaller,larger=(P,Q) if P<Q else (Q,P)
    badxs=sorted(xs[i] for i in bad)
    ans=f"{p},{g},{b}|"+','.join(map(str,smaller))+'|'+','.join(map(str,larger))+'|'+','.join(map(str,badxs))
    print('ANSWER',ans)
    open('scratch/archive/rec12_1_answer.txt','w').write(ans)
