import re, json, random, itertools
from fractions import Fraction
from collections import Counter

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_025.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
ctrl=j['control']; photo=j['photograph']; sha=j['answer_sha256']
print("nctrl",len(ctrl),"photo",photo,"sha",sha)
for c in ctrl[:5]: print(c)
# parse
pts=[]
for x,y,u,v in ctrl:
    pts.append((Fraction(x),Fraction(y),Fraction(u),Fraction(v)))
pu,pv=Fraction(photo[0]),Fraction(photo[1])

def solve_linear(A,b):
    m=len(A); n=len(A[0])
    M=[[Fraction(A[i][k]) for k in range(n)]+[Fraction(b[i])] for i in range(m)]
    piv=[]; r=0
    for col in range(n):
        pr=None
        for i in range(r,m):
            if M[i][col]!=0: pr=i; break
        if pr is None: continue
        M[r],M[pr]=M[pr],M[r]
        inv=1/M[r][col]
        M[r]=[v*inv for v in M[r]]
        for i in range(m):
            if i!=r and M[i][col]!=0:
                f=M[i][col]
                M[i]=[M[i][k]-f*M[r][k] for k in range(n+1)]
        piv.append(col); r+=1
    if len(piv)<n: return None
    for i in range(r,m):
        if all(M[i][k]==0 for k in range(n)) and M[i][n]!=0: return None
    sol=[Fraction(0)]*n
    for i,col in enumerate(piv): sol[col]=M[i][n]
    return sol

def make_eq(pt):
    x,y,u,v=pt
    # unknown order: a,b,c,d,e,f,g,h
    # a x + b y + c - u g x - u h y = 101 u
    # d x + e y + f - v g x - v h y = 101 v
    row1=[x,y,Fraction(1),0,0,0,-u*x,-u*y]; rhs1=101*u
    row2=[0,0,0,x,y,Fraction(1),-v*x,-v*y]; rhs2=101*v
    return row1,rhs1,row2,rhs2

def fit(idx):
    A=[]; b=[]
    for i in idx:
        r1,rhs1,r2,rhs2=make_eq(pts[i]); A.append(r1); b.append(rhs1); A.append(r2); b.append(rhs2)
    return solve_linear(A,b)

def apply(sol,pt):
    x,y=None,None
    return None

def matches_of(sol):
    a,b,c,d,e,f,g,h=sol
    m=[]
    for i,(x,y,u,v) in enumerate(pts):
        den=g*x+h*y+101
        if den==0: continue
        up=(a*x+b*y+c)/den; vp=(d*x+e*y+f)/den
        if up==u and vp==v: m.append(i)
    return m

rng=random.Random(42)
best=(0,None,None)
tried=0
for it in range(5000):
    idx=rng.sample(range(len(pts)),4)
    sol=fit(idx)
    if sol is None: continue
    m=matches_of(sol); tried+=1
    if len(m)>best[0]: best=(len(m),sol,m); print("new best",len(m),"idx",idx)
    if len(m)>=20: break
print("tried",tried,"best matches",best[0])
sol=best[1]; m=best[2]
print("sol",sol)
print("matched indices",m,"count",len(m))
print("unmatched",[i for i in range(len(pts)) if i not in set(m)])
# solve for source from photo
a,b,c,d,e,f,g,h=sol
# (a - pu*g) x + (b - pu*h) y = 101*pu - c
# (d - pv*g) x + (e - pv*h) y = 101*pv - f
A=[[a-pu*g, b-pu*h],[d-pv*g, e-pv*h]]; rhs=[101*pu-c, 101*pv-f]
xy=solve_linear(A,rhs)
print("photo source rational",xy)
if xy:
    print("x",xy[0],"y",xy[1],"int?",xy[0].denominator==1,xy[1].denominator==1)
    if xy[0].denominator==1 and xy[1].denominator==1:
        ans=f"{xy[0].numerator},{xy[1].numerator}"
        print("answer",ans)
        import hashlib
        print("sha match",hashlib.sha256(ans.encode()).hexdigest()==sha)
        open('perspective_answer.txt','w').write(ans)
