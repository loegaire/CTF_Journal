import sys, random, time
sys.path.append('/home/thinh/.local/lib/python3.14/site-packages')
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11')
from jet_spec import K, P, DEGREE, LINES, POINTS
import challenge as ch
import sympy as sp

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

def form_to_coeffs(vec, mons):
    # dict (a,b)->int for dehomogenized Z=1
    d={}
    for c,(a,b,g) in zip(vec,mons):
        if c: d[(a,b)] = (d.get((a,b),0)+c)%P
    return d

# univariate poly over K, list low->high
ZERO=K(0); ONE=K(1)
def trim(p):
    while p and not p[-1]: p=p[:-1]
    return p
def pdivmod(a,b):
    a=trim(a[:]); b=trim(b[:])
    if not b: raise ZeroDivisionError
    inv=ONE/b[-1]
    q=[ZERO]*(max(0,len(a)-len(b)+1))
    while len(a)>=len(b) and a:
        d=len(a)-len(b); coef=a[-1]*inv
        q[d]=coef
        for i in range(len(b)):
            a[d+i]=a[d+i]-coef*b[i]
        a=trim(a)
    return trim(q),a
def pgcd(a,b):
    a=trim(a[:]); b=trim(b[:])
    while b:
        a,b=b,pdivmod(a,b)[1]
    if a:
        inv=ONE/a[-1]
        a=[x*inv for x in a]
    return a
def peval_coeffs(d, x, ypow):
    # d: dict (a,b)->int. Return poly in Y over K: sum d[a,b] x^a Y^b
    maxb=max([b for (a,b) in d], default=0)
    out=[ZERO]*(maxb+1)
    for (a,b),c in d.items():
        out[b]=out[b]+K(c)*(x**a)
    return trim(out)
def roots_linear(p):
    p=trim(p)
    if len(p)==2:
        return [-p[0]/p[1]]
    if len(p)==1:
        return []  # constant nonzero
    if len(p)==0:
        return None # zero poly -> any y
    return 'multi'

def root_quadratic_factor(q):
    # q = sympy Poly monic over GF(P), irreducible degree 2
    c = [int(x) for x in q.all_coeffs()]  # high->low length 3
    # monic: X^2 + q1 X + q0
    q1, q0 = c[1]%P, c[2]%P
    disc = (q1*q1 - 4*q0) % P
    assert disc != 0 and pow(disc,(P-1)//2,P) == P-1, "not irreducible?"
    # sqrt(disc) in K: b*i with b^2 = -disc
    b = pow((-disc)%P, (P+1)//4, P)
    assert b*b % P == (-disc)%P
    sqrt_disc = K(0,b)
    inv2 = pow(2,-1,P)
    r1 = (K(-q1,0)+sqrt_disc)*K(inv2)
    r2 = (K(-q1,0)-sqrt_disc)*K(inv2)
    return [r1, r2]

def recover_points(F):
    mons, basis = left_kernel(F,10)
    forms = [form_to_coeffs(v, mons) for v in basis]
    X,Y=sp.symbols('X Y')
    def to_poly(d):
        return sp.Poly(sum(c*X**a*Y**b for (a,b),c in d.items()), X, Y, modulus=P)
    gs=[to_poly(d) for d in forms]
    res = sp.resultant(gs[0].as_expr(), gs[1].as_expr(), Y)
    fac = sp.factor_list(sp.Poly(res, X, modulus=P), modulus=P)[1]
    xs=[]
    for f,e in fac:
        f=sp.Poly(f,X,modulus=P)
        if f.degree()==1:
            a,b=[int(c) for c in f.all_coeffs()]
            xs.append(K((-b*pow(a,-1,P))%P, 0))
        elif f.degree()==2:
            xs.extend(root_quadratic_factor(f))
    pts=set()
    for x in xs:
        ys=[peval_coeffs(d,x,None) for d in forms]
        g=pgcd(pgcd(ys[0],ys[1]),ys[2])
        rr=roots_linear(g)
        if rr is None or rr=='multi':
            # if g is zero poly or degree>1, try fact: just note
            print("WARN gcd degree", len(g)-1 if g else 'zero', "at x", x)
            continue
        for y in rr:
            # verify all forms vanish
            ok=True
            for d in forms:
                val=ZERO
                for (a,b),c in d.items():
                    val = val + K(c)*(x**a)*(y**b)
                if val: ok=False; break
            if ok: pts.add((x,y))
    return pts, mons, basis, forms

if __name__=='__main__':
    rng = random.Random(12345)
    points = ch.geometry(rng)
    a_jets, b_jets = ch.make_jets(points, rng)
    vellum = ch.encode(list(a_jets.values()), rng)
    F = {(a,b,25-a-b): coef % P for a,b,coef in vellum}
    t0=time.time()
    pts, mons, basis, forms = recover_points(F)
    print("recovered", len(pts), "points in", time.time()-t0)
    true=set(points)
    print("exact match with truth:", pts==true)
    if pts!=true:
        print("missing", len(true-pts), "extra", len(pts-true))
        for p in list(pts-true)[:5]: print(" extra", p)
