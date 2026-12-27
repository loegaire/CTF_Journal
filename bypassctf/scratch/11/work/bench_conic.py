import sys; sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11/work')
from recover_test import *
from recover_jets_test import derivs, ev
import random, time, itertools

rng = random.Random(12345)
points = ch.geometry(rng)
a_jets, b_jets = ch.make_jets(points, rng)
vellum = ch.encode(list(a_jets.values()), rng)
glass_jets = ch.change_chart(list(b_jets.values()), rng)
glass = ch.encode(glass_jets, rng)
Fg = {(a,b,25-a-b): coef % P for a,b,coef in glass}
t0=time.time()
pts2, mons2, basis2, forms2 = recover_points(Fg)
print("glass points t", time.time()-t0)
S=list(pts2)

# fast K arithmetic as pairs (a,b) ints
def kmul(x,y): return ((x[0]*y[0]-x[1]*y[1])%P, (x[0]*y[1]+x[1]*y[0])%P)
def kadd(x,y): return ((x[0]+y[0])%P,(x[1]+y[1])%P)
def ksub(x,y): return ((x[0]-y[0])%P,(x[1]-y[1])%P)
def kinv(x):
    d=pow((x[0]*x[0]+x[1]*x[1])%P,-1,P); return (x[0]*d%P, -x[1]*d%P)
def kdiv(x,y): return kmul(x,kinv(y))
ONE=(1,0); ZERO=(0,0)
def kp(x): return (x.a,x.b)
def conic_row(p):
    x=kp(p[0]); y=kp(p[1])
    return [kmul(x,x), kmul(x,y), kmul(y,y), x, y, ONE]

def nullvec(rows):
    # rows: 5x6, returns nullspace vector or None if rank<5
    A=[r[:] for r in rows]
    piv=[]; r=0
    for c in range(6):
        p=None
        for i in range(r,5):
            if A[i][c]!=ZERO: p=i; break
        if p is None: continue
        A[r],A[p]=A[p],A[r]
        inv=kinv(A[r][c]); A[r]=[kmul(z,inv) for z in A[r]]
        for i in range(5):
            if i!=r and A[i][c]!=ZERO:
                f=A[i][c]; A[i]=[ksub(A[i][j],kmul(f,A[r][j])) for j in range(6)]
        piv.append(c); r+=1
        if r==5: break
    if r<5: return None
    free=[c for c in range(6) if c not in piv][0]
    v=[ZERO]*6; v[free]=ONE
    for i,pc in enumerate(piv):
        v[pc]=ksub(ZERO,A[i][free])
    return v

def eval_conic(co,p):
    r=conic_row(p)
    return kadd(kadd(kadd(kmul(co[0],r[0]),kmul(co[1],r[1])),kadd(kmul(co[2],r[2]),kmul(co[3],r[3]))),kadd(kmul(co[4],r[4]),co[5]))

def norm_conic(co):
    for z in co:
        if z!=ZERO: return tuple(kmul(z,kinv(z)) for z in [z]) and tuple(kdiv(w,z) for w in co)
    return None

# benchmark 2000 random 5-subsets
rows_all=[conic_row(p) for p in S]
t0=time.time()
found={}
N=3000
for t in range(N):
    idx=rng.sample(range(21),5)
    co=nullvec([rows_all[i] for i in idx])
    if co is None: continue
    cnt=[i for i in range(21) if eval_conic(co,S[i])==ZERO]
    if len(cnt)>=6:
        key=norm_conic(co)
        found[key]=cnt
print("time for",N,"samples:", time.time()-t0, "found conics", len(found))
for k,v in found.items(): print(len(v), sorted(v))
