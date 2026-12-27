import sys, random, json
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11')
import jet_spec
from jet_spec import K, P, DEGREE, LINES, POINTS
import challenge as ch

# --- test parameters ---
rng = random.Random(12345)
points = ch.geometry(rng)
print("num points", len(points), "POINTS", POINTS)
a_jets, b_jets = ch.make_jets(points, rng)
print("a_jets len", len(a_jets))
rec_curves = sorted(set((pt[0].pair(), pt[1].pair()) for pt in a_jets))
print("distinct curves", len(rec_curves))

# encode vellum
vellum = ch.encode(list(a_jets.values()), rng)
# build F coefficients dict over F_p
F = {}
for a,b,coef in vellum:
    F[(a,b,25-a-b)] = coef % P
print("F entries", len(F))

# check realness: verify coefs are mod P ints (yes)
# Build annihilator condition matrix at degree d over F_p
import itertools, math
def falling(n,k):
    r=1
    for i in range(k): r=r*(n-i)%P
    return r

def monomials3(d):
    out=[]
    for a in range(d+1):
        for b in range(d+1-a):
            out.append((a,b,d-a-b))
    return out

def kernel_mod_p(M, ncols):
    # M: list of rows (list of ints mod P), returns basis of kernel
    A=[row[:] for row in M]
    nrows=len(A)
    pivots=[]
    r=0
    for c in range(ncols):
        piv=None
        for i in range(r,nrows):
            if A[i][c]%P:
                piv=i; break
        if piv is None: continue
        A[r],A[piv]=A[piv],A[r]
        inv=pow(A[r][c],-1,P)
        A[r]=[(x*inv)%P for x in A[r]]
        for i in range(nrows):
            if i!=r and A[i][c]%P:
                f=A[i][c]
                A[i]=[(x-f*y)%P for x,y in zip(A[i],A[r])]
        pivots.append(c)
        r+=1
        if r==nrows: break
    free=[c for c in range(ncols) if c not in pivots]
    basis=[]
    for fc in free:
        v=[0]*ncols
        v[fc]=1
        for i,pc in enumerate(pivots):
            v[pc]=(-A[i][fc])%P
        basis.append(v)
    return basis, pivots

def annihilator_basis(F, d):
    mons=monomials3(d); outmons=monomials3(25-d)
    idx={m:i for i,m in enumerate(outmons)}
    rows=[]
    for (al,be,ga) in mons:
        row=[0]*len(outmons)
        for i,(aa,bb,cc) in enumerate(outmons):
            src=(aa+al,bb+be,cc+ga)
            coef=F.get(src,0)
            if coef:
                row[i]=coef*falling(src[0],al)%P*falling(src[1],be)%P*falling(src[2],ga)%P
        rows.append(row)
    basis,piv=kernel_mod_p(rows,len(outmons))
    return mons, basis

for d in range(9,12):
    mons, basis = annihilator_basis(F, d)
    print("d=",d,"monomials",len(mons),"kernel dim",len(basis))
