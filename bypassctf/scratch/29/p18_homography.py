import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, itertools, hashlib, math
from fractions import Fraction
from collections import Counter
from chainlib import parse_record
plain=open('chunk10_plain.bin','rb').read()
title,arts=parse_record(10,plain)
j=arts[0]['obs'][0]['json']
control=j['control']; photo=j['photograph']; target=j['answer_sha256']
print("control",len(control),"photo",photo)
pts=[]
for x,y,us,vs in control:
    u=Fraction(us); v=Fraction(vs)
    D=math.lcm(u.denominator, v.denominator)
    U=int(u*D); V=int(v*D)
    pts.append((x,y,U,V,D))
print("sample parsed:", pts[:4])
# fit g,h from denominator equations g x + h y = D - 101
best=None
for i,jx in itertools.combinations(range(len(pts)),2):
    x1,y1,_,_,D1=pts[i]; x2,y2,_,_,D2=pts[jx]
    det=x1*y2-x2*y1
    if det==0: continue
    # g x1 + h y1 = D1-101 ; g x2 + h y2 = D2-101
    G=( (D1-101)*y2 - (D2-101)*y1 )
    H=( x1*(D2-101) - x2*(D1-101) )
    if G%det or H%det: continue
    g=G//det; h=H//det
    cnt=sum(1 for x,y,U,V,D in pts if g*x+h*y+101==D)
    key=(g,h,cnt)
    if best is None or cnt>best[2]: best=key
print("best g,h:", best)
g,h,dcnt=best
# inliers by denominator
inl=[p for p in pts if g*p[0]+h*p[1]+101==p[4]]
print("denominator inliers:", len(inl))
# fit a,b,c from U over inliers robustly: 3 points determine; use least squares via fractions on random triples and count support
def fit3_linear(eqns):
    # eqns: list of (x,y,val) -> solve a x + b y + c = val using first 3 independent
    import itertools
    for trip in itertools.combinations(eqns,3):
        (x1,y1,v1),(x2,y2,v2),(x3,y3,v3)=trip
        det = x1*(y2-y3) - y1*(x2-x3) + (x2*y3-x3*y2)
        if det==0: continue
        # solve via determinants
        def det3(m): return m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0]) + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0])
        A=[[Fraction(x1),Fraction(y1),Fraction(1)],[Fraction(x2),Fraction(y2),Fraction(1)],[Fraction(x3),Fraction(y3),Fraction(1)]]
        b=[Fraction(v1),Fraction(v2),Fraction(v3)]
        D=det3(A)
        sol=[]
        ok=True
        for col in range(3):
            M=[row[:] for row in A]
            for i in range(3): M[i][col]=b[i]
            sol.append(det3(M)/D)
        if all(s.denominator==1 for s in sol):
            return [int(s) for s in sol]
    return None
eqsU=[(p[0],p[1],p[2]) for p in inl]
solU=None; bestc=0
for trip in itertools.combinations(eqsU,3):
    r=fit3_linear(list(trip))
    if r is None: continue
    c=sum(1 for x,y,U in eqsU if r[0]*x+r[1]*y+r[2]==U)
    if c>bestc: bestc=c; solU=r
print("abc:", solU, "support", bestc)
eqsV=[(p[0],p[1],p[3]) for p in inl]
solV=None; bestc=0
for trip in itertools.combinations(eqsV,3):
    r=fit3_linear(list(trip))
    if r is None: continue
    c=sum(1 for x,y,V in eqsV if r[0]*x+r[1]*y+r[2]==V)
    if c>bestc: bestc=c; solV=r
print("def:", solV, "support", bestc)
a,b,c=solU; d,e,f=solV
# verify full homography inliers
def check(x,y,U,V,D):
    return (a*x+b*y+c)==U and (d*x+e*y+f)==V and (g*x+h*y+101)==D
inlfull=[p for p in pts if check(*p)]
print("full inliers:", len(inlfull), "of", len(pts))
# invert at photograph
u=Fraction(photo[0]); v=Fraction(photo[1])
# (a - u g) x + (b - u h) y = 101 u - c ; (d - v g) x + (e - v h) y = 101 v - f
A11=a-u*g; A12=b-u*h; B1=101*u-c
A21=d-v*g; A22=e-v*h; B2=101*v-f
det=A11*A22-A12*A21
x=(B1*A22-A12*B2)/det
y=(A11*B2-B1*A21)/det
print("solved x,y:", x, y, "float", float(x), float(y))
for fx in (x,):
    if fx.denominator==1 and 1<=fx<=11 and y.denominator==1 and 1<=y<=11:
        ans=f"{fx},{y}"
        print("ANSWER:", ans, "sha match:", hashlib.sha256(ans.encode()).hexdigest()==target)
        if hashlib.sha256(ans.encode()).hexdigest()==target: open('p18_homography_ans.txt','w').write(ans)
# also try rounded
import math as m
rx,ry=round(float(x)),round(float(y))
print("rounded:", rx, ry, "sha match:", hashlib.sha256(f"{rx},{ry}".encode()).hexdigest()==target)
