import re, json, itertools, random, hashlib
from fractions import Fraction
from collections import Counter

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_050.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
# ---- Projective Alphabet ----
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
P=j['p']; probes=j['probes']; target=j['target']; sha=j['answer_sha256']
INF=257
print("P",P,"nprobes",len(probes),"ntarget",len(target),"sha",sha,"values max",max(max(a,b) for a,b in probes))
def nullvec4(rows,p):
    # rows list of 4-coeff lists; find nonzero null vector if dim>=1
    M=[[x%p for x in row] for row in rows]
    m=len(M); n=4; piv=[]; r=0
    for col in range(n):
        pr=None
        for i in range(r,m):
            if M[i][col]%p: pr=i; break
        if pr is None: continue
        M[r],M[pr]=M[pr],M[r]
        inv=pow(M[r][col],-1,p); M[r]=[(v*inv)%p for v in M[r]]
        for i in range(m):
            if i!=r and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][k]-f*M[r][k])%p for k in range(n)]
        piv.append(col); r+=1
        if r==m: break
    free=[c for c in range(n) if c not in piv]
    if not free: return None
    # set first free var=1, others 0
    fv=free[0]
    v=[0]*n; v[fv]=1
    for i,col in enumerate(piv):
        v[col]=(-M[i][fv])%p
    return v
def to_hom(x):
    return (1,0) if x==INF else (x%P,1)
def apply_M(M,x):
    a,b,c,d=M
    xn,xd=to_hom(x)
    num=(a*xn+b*xd)%P; den=(c*xn+d*xd)%P
    if den==0: return INF
    return (num*pow(den,-1,P))%P
def fit3(tri):
    rows=[]
    for x,y in tri:
        xn,xd=to_hom(x); yn,yd=to_hom(y)
        # (a*xn+b*xd)*yd - (c*xn+d*xd)*yn =0
        rows.append([(xn*yd)%P,(xd*yd)%P,(-xn*yn)%P,(-xd*yn)%P])
    v=nullvec4(rows,P)
    if v is None: return None
    a,b,c,d=v
    if (a*d-b*c)%P==0: return None
    return (a,b,c,d)
best_count=-1; best_models={}
for comb in itertools.combinations(range(len(probes)),3):
    tri=[probes[i] for i in comb]
    M=fit3(tri)
    if M is None: continue
    cnt=sum(1 for x,y in probes if apply_M(M,x)==y)
    if cnt>=32:
        # normalize projective matrix: scale so first nonzero=1
        vals=list(M); nz=next(v for v in vals if v%P)
        inv=pow(nz,-1,P); norm=tuple((v*inv)%P for v in vals)
        best_models.setdefault(norm,cnt)
print("models with >=32 matches",len(best_models))
for M,cnt in sorted(best_models.items(), key=lambda z:-z[1])[:10]:
    print("count",cnt,"M",M)
# pick best
M=max(best_models,key=lambda k:best_models[k]); cnt=best_models[M]
print("chosen M",M,"count",cnt)
# targets: forward and inverse
def inv_matrix(M):
    a,b,c,d=M; return (d%P,(-b)%P,(-c)%P,a%P)
Minv=inv_matrix(M)
for name,MM in [('forward',M),('inverse',Minv)]:
    vals=[apply_M(MM,x) for x in target]
    print(name,"vals",vals)
    if all(v<=255 for v in vals):
        bs=bytes(vals)
        print("  bytes",bs,"sha match",hashlib.sha256(bs).hexdigest()==sha)
        if hashlib.sha256(bs).hexdigest()==sha:
            print("  projective answer:",bs)
            open('projective50_answer.txt','wb').write(bs)
# ---- Perspective Survey ----
j2=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
ctrl=j2['control']; photo=j2['photograph']; sha2=j2['answer_sha256']
print("perspective nctrl",len(ctrl),"photo",photo,"sha",sha2)
pts=[(Fraction(x),Fraction(y),Fraction(u),Fraction(v)) for x,y,u,v in ctrl]
pu,pv=Fraction(photo[0]),Fraction(photo[1])
def solve_linear(A,b):
    m=len(A); n=len(A[0])
    MM=[[Fraction(A[i][k]) for k in range(n)]+[Fraction(b[i])] for i in range(m)]
    piv=[]; r=0
    for col in range(n):
        pr=None
        for i in range(r,m):
            if MM[i][col]!=0: pr=i; break
        if pr is None: continue
        MM[r],MM[pr]=MM[pr],MM[r]; inv=1/MM[r][col]; MM[r]=[v*inv for v in MM[r]]
        for i in range(m):
            if i!=r and MM[i][col]!=0:
                f=MM[i][col]; MM[i]=[MM[i][k]-f*MM[r][k] for k in range(n+1)]
        piv.append(col); r+=1
    for i in range(r,m):
        if all(MM[i][k]==0 for k in range(n)) and MM[i][n]!=0: return None
    if len(piv)<n: return None
    sol=[Fraction(0)]*n
    for i,col in enumerate(piv): sol[col]=MM[i][n]
    return sol
def fit_h(idx):
    A=[]; b=[]
    for i in idx:
        x,y,u,v=pts[i]
        A.append([x,y,Fraction(1),0,0,0,-u*x,-u*y]); b.append(101*u)
        A.append([0,0,0,x,y,Fraction(1),-v*x,-v*y]); b.append(101*v)
    return solve_linear(A,b)
def matches_h(sol):
    a,b,c,d,e,f,g,h=sol; m=[]
    for i,(x,y,u,v) in enumerate(pts):
        den=g*x+h*y+101
        if den==0: continue
        if (a*x+b*y+c)/den==u and (d*x+e*y+f)/den==v: m.append(i)
    return m
rng=random.Random(42); bestp=(0,None,None)
for it in range(5000):
    idx=rng.sample(range(len(pts)),4)
    sol=fit_h(idx)
    if sol is None: continue
    m=matches_h(sol)
    if len(m)>bestp[0]:
        bestp=(len(m),sol,m); print("persp new best",len(m),idx)
    if len(m)>=20: break
print("persp best matches",bestp[0],"unmatched",[i for i in range(len(pts)) if i not in set(bestp[2])])
sol=bestp[1]; a,b,c,d,e,f,g,h=sol
A2=[[a-pu*g,b-pu*h],[d-pv*g,e-pv*h]]; rhs=[101*pu-c,101*pv-f]
xy=solve_linear(A2,rhs)
print("photo source",xy)
if xy:
    print("int?",xy[0].denominator==1,xy[1].denominator==1)
    if xy[0].denominator==1 and xy[1].denominator==1:
        ans=f"{xy[0].numerator},{xy[1].numerator}"
        print("persp answer",ans,"sha match",hashlib.sha256(ans.encode()).hexdigest()==sha2)
        open('perspective50_answer.txt','w').write(ans)
