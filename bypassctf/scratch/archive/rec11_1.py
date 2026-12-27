import json, random
d=json.load(open('scratch/archive/folio11.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
p=o['modulus']; rows=o['rows']; deg=o['degree_each']; badn=o['bad_pairs']; eras=o['erasures']
print('p',p,'rows',len(rows),'deg',deg,'bad',badn,'eras',eras,'answer_sha?',o.get('answer_sha256'))
rows=[r for r in rows if r.get('unordered_pair') is not None]
print('surviving rows',len(rows))
xs=[r['x'] for r in rows]; pairs=[r['unordered_pair'] for r in rows]
sums=[(a+b)%p for a,b in pairs]; prods=[(a*b)%p for a,b in pairs]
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
    r=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]=(r[i+j]+x*y)%p
    return r
def psub(a,b):
    n=max(len(a),len(b)); return [((a[i] if i<len(a) else 0)-(b[i] if i<len(b) else 0))%p for i in range(n)]
def pscale(a,s): return [(v*s)%p for v in a]
def poly_sqrt(V,deg):
    V=V+[0]*(2*deg+1-len(V))
    lead=V[2*deg]%p
    if lead==0: return None,False
    if pow(lead,(p-1)//2,p)!=1: return None,False
    if p%4==3: r=pow(lead,(p+1)//4,p)
    else:
        # tonelli
        q=p-1; s=0
        while q%2==0: q//=2; s+=1
        z=next(x for x in range(2,p) if pow(x,(p-1)//2,p)==p-1)
        m=s; c=pow(z,q,p); t=pow(lead,q,p); r=pow(lead,(q+1)//2,p)
        while t!=1:
            i=0; tt=t
            while tt!=1: tt=tt*tt%p; i+=1
            b=pow(c,1<<(m-i-1),p); m=i; c=b*b%p; t=t*c%p; r=r*b%p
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
# fit S degree<=7
S=None; goodS=None
for trial in range(5000):
    sub=random.sample(range(len(rows)),8)
    if len(set(xs[i] for i in sub))<8: continue
    co=interp([(xs[i],sums[i]) for i in sub],p)
    if co is None: continue
    good=[i for i in range(len(rows)) if ev(co,xs[i],p)==sums[i]]
    if len(good)==len(rows)-badn:
        S=co; goodS=good; print('S found trial',trial,'coef',S,'good',len(good),'goodidx',good); break
# fit T degree<=14
T=None; goodT=None
for trial in range(200000):
    sub=random.sample(range(len(rows)),15)
    if len(set(xs[i] for i in sub))<15: continue
    co=interp([(xs[i],prods[i]) for i in sub],p)
    if co is None: continue
    good=[i for i in range(len(rows)) if ev(co,xs[i],p)==prods[i]]
    if len(good)==len(rows)-badn:
        T=co; goodT=good; print('T found trial',trial,'good',len(good),'same good as S',set(good)==set(goodS)); break
if S and T:
    V=psub(pmul(S,S),pscale(T,4))
    while len(V)>15 and V[-1]==0: V.pop()
    D,ok=poly_sqrt(V,7)
    print('sqrt ok',ok,'D',D)
    inv2=pow(2,-1,p)
    S8=S+[0]*(8-len(S))
    P=[((S8[i]+D[i])*inv2)%p for i in range(8)]
    Q=[((S8[i]-D[i])*inv2)%p for i in range(8)]
    print('P',P,'Q',Q,'deg7?',P[-1]!=0,Q[-1]!=0,'leading differ',P[-1]!=Q[-1])
    print('sum ok',[(P[i]+Q[i])%p for i in range(8)]==S8[:8])
    print('prod ok',pmul(P,Q)[:len(T)]==T[:len(pmul(P,Q))] or pmul(P,Q)==T)
    # verify all good rows unordered pair matches
    def okrow(i):
        vals=[ev(P,xs[i],p),ev(Q,xs[i],p)]
        return sorted(vals)==sorted([v%p for v in pairs[i]])
    okbad=[i for i in range(len(rows)) if not okrow(i)]
    print('bad count',len(okbad),'xs',[xs[i] for i in okbad])
    smaller,larger=(P,Q) if P<Q else (Q,P)
    badxs=sorted(xs[i] for i in okbad)
    ans=','.join(map(str,smaller))+'|'+','.join(map(str,larger))+'|'+','.join(map(str,badxs))
    print('ANSWER',ans)
    open('scratch/archive/rec11_1_answer.txt','w').write(ans)
