import sys, random
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11')
from jet_spec import K, P, DEGREE, LINES, POINTS
import challenge as ch

rng = random.Random(12345)
points = ch.geometry(rng)
a_jets, b_jets = ch.make_jets(points, rng)
vellum = ch.encode(list(a_jets.values()), rng)
F = {(a,b,25-a-b): coef % P for a,b,coef in vellum}

def falling(n,k):
    r=1
    for i in range(k): r=r*(n-i)%P
    return r
def monomials3(d):
    return [(a,b,d-a-b) for a in range(d+1) for b in range(d+1-a)]
def rref(M, ncols):
    A=[row[:] for row in M]; nrows=len(A); pivots=[]; r=0
    for c in range(ncols):
        piv=None
        for i in range(r,nrows):
            if A[i][c]%P: piv=i; break
        if piv is None: continue
        A[r],A[piv]=A[piv],A[r]
        inv=pow(A[r][c],-1,P)
        A[r]=[(x*inv)%P for x in A[r]]
        for i in range(nrows):
            if i!=r and A[i][c]%P:
                f=A[i][c]
                A[i]=[(x-f*y)%P for x,y in zip(A[i],A[r])]
        pivots.append(c); r+=1
        if r==nrows: break
    return A,pivots

def left_kernel(F, d):
    mons=monomials3(d); outmons=monomials3(25-d)
    rows=[]
    for (al,be,ga) in mons:
        row=[]
        for (aa,bb,cc) in outmons:
            src=(aa+al,bb+be,cc+ga)
            coef=F.get(src,0)
            row.append(coef*falling(src[0],al)%P*falling(src[1],be)%P*falling(src[2],ga)%P if coef else 0)
        rows.append(row)
    # left kernel = kernel of transpose (outdim x indim)
    outdim=len(outmons); indim=len(mons)
    Mt=[[rows[j][i] for j in range(indim)] for i in range(outdim)]
    A,piv=rref(Mt, indim)
    free=[c for c in range(indim) if c not in piv]
    basis=[]
    for fc in free:
        v=[0]*indim; v[fc]=1
        for i,pc in enumerate(piv):
            v[pc]=(-A[i][fc])%P
        basis.append(v)
    return mons, basis

for d in range(9,12):
    mons,basis = left_kernel(F,d)
    print("d=",d,"indim",len(mons),"left kernel dim",len(basis))

# verify at d=10 that basis forms, evaluated in K at each point, satisfy g(p)=0, Dg(p)=0, D2g(p)=0
mons,basis = left_kernel(F,10)
def eval_form(coeffs, mons, x, y):
    # dehomogenize Z=1: sum coeffs * x^a y^b
    s=K(0)
    for c,(a,b,g) in zip(coeffs,mons):
        if c: s += K(c)* (x**a)*(y**b)
    return s
def D_form(coeffs,mons,x,y):
    # (d/dx + s d/dy) doesn't work; need derivative wrt x,y separately
    gx=gy=K(0)
    for c,(a,b,g) in zip(coeffs,mons):
        if c:
            if a: gx += K(c*a)* (x**(a-1))*(y**b)
            if b: gy += K(c*b)* (x**a)*(y**(b-1))
    return gx,gy
def D2_form(coeffs,mons,x,y,s,c):
    gxx=gxy=gyy=gy=K(0)
    for co,(a,b,g) in zip(coeffs,mons):
        if not co: continue
        if a>=2: gxx += K(co*a*(a-1))*(x**(a-2))*(y**b)
        if a>=1 and b>=1: gxy += K(co*a*b)*(x**(a-1))*(y**(b-1))
        if b>=2: gyy += K(co*b*(b-1))*(x**a)*(y**(b-2))
        if b>=1: gy += K(co*b)*(x**a)*(y**(b-1))
    return gxx + K(2)*s*gxy + s*s*gyy + K(2)*c*gy

ok=True
for pt in points:
    x,y = pt
    if x not in [j[0] for j in a_jets]:
        # find jet
        pass
    jet = None
    for j in a_jets.values():
        if j[0]==x and j[1]==y: jet=j; break
    s,c = jet[2], jet[3]
    for coeffs in basis:
        v=eval_form(coeffs,mons,x,y)
        gx,gy=D_form(coeffs,mons,x,y)
        dg = gx + s*gy
        d2 = D2_form(coeffs,mons,x,y,s,c)
        if v or dg or d2:
            ok=False
            print("FAIL at pt", x,y, v, dg, d2); break
    if not ok: break
print("annihilator forms vanish on all a-jets to order 2:", ok)
