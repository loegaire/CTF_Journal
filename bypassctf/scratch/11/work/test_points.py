import sys, random, time
sys.path.append('/home/thinh/.local/lib/python3.14/site-packages')
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11')
from jet_spec import K, P, DEGREE, LINES, POINTS
import challenge as ch
import sympy as sp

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
    outdim=len(outmons); indim=len(mons)
    Mt=[[rows[j][i] for j in range(indim)] for i in range(outdim)]
    A,piv=rref(Mt, indim)
    free=[c for c in range(indim) if c not in piv]
    basis=[]
    for fc in free:
        v=[0]*indim; v[fc]=1
        for i,pc in enumerate(piv): v[pc]=(-A[i][fc])%P
        basis.append(v)
    return mons, basis

t0=time.time()
mons, basis = left_kernel(F,10)
print("kernel dim", len(basis), "t", time.time()-t0)
X,Y = sp.symbols('X Y')
def to_poly(vec):
    return sp.Poly(sum(int(c)*X**a*Y**b for c,(a,b,g) in zip(vec,mons) if c), X, Y, modulus=P)
g1=to_poly(basis[0]); g2=to_poly(basis[1]); g3=to_poly(basis[2])
print("degrees", g1.degree(), g2.degree(), g3.degree())
t0=time.time()
res = sp.resultant(g1.as_expr(), g2.as_expr(), Y)
print("resultant computed t", time.time()-t0, "deg", sp.Poly(res, X).degree())
t0=time.time()
fac = sp.factor_list(sp.Poly(res, X, modulus=P), modulus=P)
print("factor_list t", time.time()-t0)
print("num factors", len(fac[1]))
degs={}
for f,e in fac[1]:
    degs[f.degree()]=degs.get(f.degree(),0)+1
print("factor degree histogram", degs)
print("true points sample:", [(p[0].pair(),p[1].pair()) for p in points[:3]])
