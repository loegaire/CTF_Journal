import sys; sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/11/work')
from recover_test import *
from recover_jets_test import derivs, ev
import random, time, itertools
import challenge as ch
from jet_spec import K, P

# ---------- fast K pair arithmetic ----------
def kp(x):
    if hasattr(x,'a'): return (x.a,x.b)
    return (x[0],x[1])
def kmul(x,y): return ((x[0]*y[0]-x[1]*y[1])%P, (x[0]*y[1]+x[1]*y[0])%P)
def kadd(x,y): return ((x[0]+y[0])%P,(x[1]+y[1])%P)
def ksub(x,y): return ((x[0]-y[0])%P,(x[1]-y[1])%P)
def kneg(x): return ((-x[0])%P,(-x[1])%P)
def kinv(x):
    d=pow((x[0]*x[0]+x[1]*x[1])%P,-1,P); return (x[0]*d%P, (-x[1])*d%P)
def kdiv(x,y): return kmul(x,kinv(y))
ONE=(1,0); ZERO=(0,0)

def k_pow(x,e):
    r=ONE; b=x
    while e:
        if e&1: r=kmul(r,b)
        b=kmul(b,b); e>>=1
    return r

def kroots_poly_linear(coeffs, field='K'):
    # coeffs low->high over F_p ints; find roots in F_p of poly (assumed splits into linear over Fp)
    # use cantor-zassenhaus: gcd with x^p - x gives all Fp roots; then split
    pass

# ---------- polynomial arithmetic over K pairs ----------
def ptrim(a):
    while a and a[-1]==ZERO: a.pop()
    return a
def pdivmod(a,b):
    a=a[:]; b=ptrim(b[:])
    inv=kinv(b[-1]); q=[ZERO]*max(0,len(a)-len(b)+1)
    while len(a)>=len(b) and a:
        d=len(a)-len(b); coef=kmul(a[-1],inv); q[d]=coef
        for i in range(len(b)):
            a[d+i]=ksub(a[d+i],kmul(coef,b[i]))
        ptrim(a)
    return ptrim(q), a
def pgcd(a,b):
    a=ptrim(a[:]); b=ptrim(b[:])
    while b:
        a,b=b,pdivmod(a,b)[1]
    if a:
        inv=kinv(a[-1]); a=[kmul(x,inv) for x in a]
    return a
def pmulmod(a,b,mod):
    prod=[ZERO]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x==ZERO: continue
        for j,y in enumerate(b):
            if y!=ZERO: prod[i+j]=kadd(prod[i+j],kmul(x,y))
    return pdivmod(prod,mod)[1]
def ppowmod(a,e,mod):
    r=[ONE]; b=pdivmod(a[:],mod)[1]
    while e:
        if e&1: r=pmulmod(r,b,mod)
        b=pmulmod(b,b,mod); e>>=1
    return r

def split_fp_roots(poly_coeffs):
    random.seed(1234567)
    # poly_coeffs: list over K representing poly with coefficients in F_p (b=0) possibly on i-axis
    # normalize: divide by first nonzero
    p=ptrim(poly_coeffs[:])
    if not p: return []
    lead=p[-1]
    p=[kdiv(x,lead) for x in p]
    # find roots in Fp: gcd with x^p - x
    # compute x^p mod p
    x=[ZERO,ONE]
    xp=ppowmod(x,P,p)  # x^p mod p
    h=pgcd(ksub_poly(xp,[ZERO,ONE]), p)  # gcd with x^p - x
    roots=[]
    # h splits into linear factors over Fp -> split with CZ
    def split(h):
        d=len(h)-1
        if d<=0: return
        if d==1:
            roots.append(kdiv(kneg(h[0]), h[1])); return
        import random as _r
        tries=0
        while True:
            tries+=1
            if tries>200:
                raise RuntimeError("split failed")
            a=[(_r.randrange(P),0) for _ in range(len(h)-1)]
            a=ptrim(a)
            if not a: continue
            b=ppowmod(a,(P-1)//2,h)
            g=pgcd(ksub_poly(b,[ONE]), h)
            if 0 < len(g)-1 < d:
                split(g); split(pdivmod(h,g)[0]); return
    split(h)
    return roots

def ksub_poly(a,b):
    n=max(len(a),len(b)); out=[]
    for i in range(n):
        x=a[i] if i<len(a) else ZERO
        y=b[i] if i<len(b) else ZERO
        out.append(ksub(x,y))
    return ptrim(out)

# ---------- conic helpers ----------
def conic_row(p):
    x=kp(p[0]); y=kp(p[1])
    return [kmul(x,x), kmul(x,y), kmul(y,y), x, y, ONE]
def nullvec(rows, ncols=6):
    nr=len(rows); A=[r[:] for r in rows]; piv=[]; r=0
    for c in range(ncols):
        p=None
        for i in range(r,nr):
            if A[i][c]!=ZERO: p=i; break
        if p is None: continue
        A[r],A[p]=A[p],A[r]
        inv=kinv(A[r][c]); A[r]=[kmul(z,inv) for z in A[r]]
        for i in range(nr):
            if i!=r and A[i][c]!=ZERO:
                f=A[i][c]; A[i]=[ksub(A[i][j],kmul(f,A[r][j])) for j in range(ncols)]
        piv.append(c); r+=1
        if r==nr: break
    free=[c for c in range(ncols) if c not in piv]
    if len(free)!=1: return None
    fc=free[0]; v=[ZERO]*ncols; v[fc]=ONE
    for i,pc in enumerate(piv): v[pc]=ksub(ZERO,A[i][fc])
    return v
def eval_conic(co,p):
    r=conic_row(p)
    s=ZERO
    for c,rr in zip(co,r): s=kadd(s,kmul(c,rr))
    return s
def norm_vec(v):
    for z in v:
        if z!=ZERO:
            inv=kinv(z); return tuple(kmul(w,inv) for w in v)
    return None

def find_conics(S, want=7, verbose=False):
    rows_all=[conic_row(p) for p in S]
    found={}
    t0=time.time()
    for comb in itertools.combinations(range(len(S)),5):
        co=nullvec([rows_all[i] for i in comb])
        if co is None: continue
        ys=[i for i in range(len(S)) if eval_conic(co,S[i])==ZERO]
        if len(ys)>=6:
            key=norm_vec(co)
            if key not in found:
                found[key]=tuple(ys)
                if verbose: print("conic found with",len(ys),"pts",ys,"t=%.2f"%(time.time()-t0))
                if len(found)==want: break
    return found, time.time()-t0

# ---------- general linear algebra over K pairs ----------
def nullspace(rows, ncols):
    A=[r[:] for r in rows]; nr=len(A); piv=[]; r=0
    for c in range(ncols):
        p=None
        for i in range(r,nr):
            if A[i][c]!=ZERO: p=i; break
        if p is None: continue
        A[r],A[p]=A[p],A[r]
        inv=kinv(A[r][c]); A[r]=[kmul(z,inv) for z in A[r]]
        for i in range(nr):
            if i!=r and A[i][c]!=ZERO:
                f=A[i][c]; A[i]=[ksub(A[i][j],kmul(f,A[r][j])) for j in range(ncols)]
        piv.append(c); r+=1
        if r==nr: break
    free=[c for c in range(ncols) if c not in piv]
    basis=[]
    for fc in free:
        v=[ZERO]*ncols; v[fc]=ONE
        for i,pc in enumerate(piv): v[pc]=ksub(ZERO,A[i][fc])
        basis.append(v)
    return basis

def mat_inv(M):
    n=len(M)
    A=[M[i][:]+[ONE if i==j else ZERO for j in range(n)] for i in range(n)]
    for c in range(n):
        p=None
        for i in range(c,n):
            if A[i][c]!=ZERO: p=i; break
        assert p is not None, "singular"
        A[c],A[p]=A[p],A[c]
        inv=kinv(A[c][c]); A[c]=[kmul(z,inv) for z in A[c]]
        for i in range(n):
            if i!=c and A[i][c]!=ZERO:
                f=A[i][c]; A[i]=[ksub(A[i][j],kmul(f,A[c][j])) for j in range(2*n)]
    return [row[n:] for row in A]

def mat_transpose(M): return [list(col) for col in zip(*M)]
def mat_mulvec(M,v): return [kadd(kadd(kmul(M[i][0],v[0]),kmul(M[i][1],v[1])),kmul(M[i][2],v[2])) for i in range(3)]

def pt_h(p): return (kp(p[0]), kp(p[1]), ONE)
def h_to_aff(v):
    assert v[2]!=ZERO
    iz=kinv(v[2])
    return (kmul(v[0],iz), kmul(v[1],iz))

def line_through_pts(p,q):
    a=ksub(p[1],q[1]); b=ksub(q[0],p[0]); c=ksub(kmul(p[0],q[1]),kmul(q[0],p[1]))
    v=(a,b,c)
    for z in v:
        if z!=ZERO:
            inv=kinv(z); return tuple(kmul(w,inv) for w in v)
    raise ValueError

def lines_of_pointset(S):
    # S: list of K affine pts; find lines with >=6 points
    from collections import defaultdict
    cnt=defaultdict(set)
    for i,j in itertools.combinations(range(len(S)),2):
        l=line_through_pts(kp(S[i][0]),kp(S[i][1])) if False else None
    # redo cleanly with pairs
    cnt={}
    for i,j in itertools.combinations(range(len(S)),2):
        p=(kp(S[i][0]),kp(S[i][1])); q=(kp(S[j][0]),kp(S[j][1]))
        l=line_through_pts(p,q)
        if l not in cnt: cnt[l]=set()
        cnt[l].add(i); cnt[l].add(j)
    lines=[(l,pts) for l,pts in cnt.items() if len(pts)>=6]
    # canonical: normalize lines & dedupe
    out={}
    for l,pts in lines:
        out[l]=pts
    return out

def fit_projectivity(src_lines, dst_lines):
    # src_lines,dst_lines: list of normalized 3-vectors (K pairs). find R with R^{-T} src_i ~ dst_i
    # equivalently D=R^{-T}: D src_i ~ dst_i.
    def cross(u,v):
        return (ksub(kmul(u[1],v[2]),kmul(u[2],v[1])),
                ksub(kmul(u[2],v[0]),kmul(u[0],v[2])),
                ksub(kmul(u[0],v[1]),kmul(u[1],v[0])))
    for perm in itertools.permutations(range(len(dst_lines)),4):
        rows=[]
        for si,di in zip(range(4),perm):
            a=src_lines[si]; b=dst_lines[di]
            # b x (D a)=0 ; rows linear in entries of D (row-major D[0..2][0..2])
            # first eq: b1*w2 - b2*w1 where w_i = sum_j D[i][j] a_j
            eq=[]
            for i in range(3): eq.append(ZERO)
            # build 3 equations
            e0=[ZERO]*9; e1=[ZERO]*9; e2=[ZERO]*9
            for j in range(3):
                # w1 = row1 . a
                e0[3+j]=kmul(b[1],a[j])    # b1*w2? careful: cross = (b1 w2 - b2 w1, b2 w0 - b0 w2, b0 w1 - b1 w0)
            # let's just fill directly:
            # cross(b,w)[0] = b1 w2 - b2 w1: w2=row2.a ; w1=row1.a
            e0=[ZERO]*9
            for j in range(3):
                e0[6+j]=kmul(b[1],a[j])
                e0[3+j]=ksub(e0[3+j], kmul(b[2],a[j]))
            e1=[ZERO]*9
            for j in range(3):
                e1[j]=kmul(b[2],a[j])
                e1[6+j]=ksub(e1[6+j], kmul(b[0],a[j]))
            e2=[ZERO]*9
            for j in range(3):
                e2[3+j]=kmul(b[0],a[j])
                e2[j]=ksub(e2[j], kmul(b[1],a[j]))
            rows.extend([e0,e1,e2])
        ns=nullspace(rows,9)
        if len(ns)!=1: continue
        D=[ns[0][0:3],ns[0][3:6],ns[0][6:9]]
        # verify all 4 correspondences
        ok=True
        for si,di in zip(range(4),perm):
            w=mat_mulvec(D,src_lines[si]); b=dst_lines[di]
            cr=cross(b,w)
            if any(z!=ZERO for z in cr): ok=False; break
        if not ok: continue
        # try to extend to remaining src lines
        mapping={si:di for si,di in zip(range(4),perm)}
        used=set(perm)
        for si in range(4,len(src_lines)):
            w=mat_mulvec(D,src_lines[si])
            for di in range(len(dst_lines)):
                if di in used: continue
                cr=cross(dst_lines[di],w)
                if all(z==ZERO for z in cr):
                    mapping[si]=di; used.add(di); break
            else:
                ok=False; break
        if ok and len(mapping)==len(src_lines):
            return D, mapping
    return None, None

if __name__=='__main__':
    random.seed(1)
    rng = random.Random(12345)
    points = ch.geometry(rng)
    a_jets, b_jets = ch.make_jets(points, rng)
    vellum = ch.encode(list(a_jets.values()), rng)
    glass_jets = ch.change_chart(list(b_jets.values()), rng)
    glass = ch.encode(glass_jets, rng)
    Fv = {(a,b,25-a-b): coef % P for a,b,coef in vellum}
    Fg = {(a,b,25-a-b): coef % P for a,b,coef in glass}

    # recover vellum
    ptsA, monsA, basisA, formsA = recover_points(Fv)
    print("vellum pts", len(ptsA))
    dsA=[derivs(d) for d in formsA]
    jetsA={}
    for (x,y) in ptsA:
        for (dx,dy,dxx,dxy,dyy) in dsA:
            gy=ev(dy,x,y)
            if not gy: continue
            gx=ev(dx,x,y); s=-gx/gy
            gxx=ev(dxx,x,y); gxy=ev(dxy,x,y); gyy=ev(dyy,x,y)
            c=-(gxx+K(2)*s*gxy+s*s*gyy)/(K(2)*gy)
            jetsA[(x,y)]=(s,c); break
    print("vellum jets", len(jetsA))

    # recover glass
    ptsG, monsG, basisG, formsG = recover_points(Fg)
    dsG=[derivs(d) for d in formsG]
    jetsG={}
    for (x,y) in ptsG:
        for (dx,dy,dxx,dxy,dyy) in dsG:
            gy=ev(dy,x,y)
            if not gy: continue
            gx=ev(dx,x,y); s=-gx/gy
            gxx=ev(dxx,x,y); gxy=ev(dxy,x,y); gyy=ev(dyy,x,y)
            c=-(gxx+K(2)*s*gxy+s*s*gyy)/(K(2)*gy)
            jetsG[(x,y)]=(s,c); break
    print("glass jets", len(jetsG))

    # find conics among glass points
    S=list(ptsG)
    found, dt = find_conics(S, want=7, verbose=True)
    print("conics found", len(found), "in %.2fs"%dt)
    cons=[(norm_vec(list(k)), set(v)) for k,v in found.items()]
    # verify structure
    from collections import Counter
    cc=Counter()
    for co,ps in cons:
        for i in ps: cc[i]+=1
    print("point conic multiplicities", Counter(cc.values()), "num pts covered", len(cc))
    # find conjugate pairs
    def conj_co(co): return tuple((z[0], (-z[1])%P) for z in co)
    conj_map={tuple(co):i for i,(co,ps) in enumerate(cons)}
    pairs=[]; realcs=[]
    for i,(co,ps) in enumerate(cons):
        c2=conj_co(co)
        if c2 in conj_map:
            j=conj_map[c2]
            if i==j: realcs.append(i)
            elif i<j: pairs.append((i,j))
        else:
            print("unmatched conic", i)
    print("conjugate pairs", pairs, "real conics", realcs)

    # choose a conjugate pair; h = common P' point
    i,j=pairs[0]
    co1,ps1=cons[i]; co2,ps2=cons[j]
    common=ps1 & ps2
    print("common pts of conjugate pair:", common)
    hi=list(common)[0]
    hx,hy=kp(S[hi][0]),kp(S[hi][1])
    print("h rational?", hx[1]==0 and hy[1]==0)

    # build linear and quadratic forms at h for both conics
    def local_forms(co,hx,hy):
        c0,c1,c2,c3,c4,c5=co
        # L = grad at h
        a=kadd(kadd(kmul((2,0),kmul(c0,hx)),kmul(c1,hy)),c3)
        b=kadd(kadd(kmul(c1,hx),kmul((2,0),kmul(c2,hy))),c4)
        return (a,b),(c0,c1,c2)
    (a1,b1),Q1=local_forms(co1,hx,hy)
    (a2,b2),Q2=local_forms(co2,hx,hy)
    # f(r) = L1(r,1)*Q2(r,1) - L2(r,1)*Q1(r,1)
    def mul_poly(x,y):
        out=[ZERO]*(len(x)+len(y)-1)
        for ii,xx in enumerate(x):
            for jj,yy in enumerate(y): out[ii+jj]=kadd(out[ii+jj],kmul(xx,yy))
        return out
    L1p=[b1,a1]; L2p=[b2,a2]
    Q1p=[Q1[2],Q1[1],Q1[0]]  # c2 + c1 r + c0 r^2
    Q2p=[Q2[2],Q2[1],Q2[0]]
    f=ksub_poly(mul_poly(L1p,Q2p), mul_poly(L2p,Q1p))
    f=ptrim(f)
    print("f degree", len(f)-1, "coeffs b-only?", all(z[1]%P==0 for z in f) or all(z[0]%P==0 for z in f))
    roots=split_fp_roots(f)
    roots=list(set(roots))
    print("direction roots", roots)
    # also handle infinity if degree<3
    dirs=[(r,ONE) for r in roots]
    if len(f)-1 < 3:
        for _ in range(3-(len(f)-1)): dirs.append((ONE,ZERO))
    print("dirs", len(dirs))
    qs=[]
    for (u,v) in dirs:
        L1=kadd(kmul(a1,u),kmul(b1,v)); Q1v=kadd(kadd(kmul(Q1[0],kmul(u,u)),kmul(Q1[1],kmul(u,v))),kmul(Q1[2],kmul(v,v)))
        if Q1v==ZERO:
            print("Q1v zero dir"); continue
        t=ksub(ZERO,kdiv(L1,Q1v))
        qx=kadd(hx,kmul(t,u)); qy=kadd(hy,kmul(t,v))
        q=(qx,qy)
        # verify on all conics
        if all(eval_conic(list(co),q)==ZERO for co,ps in cons):
            qs.append(q)
        else:
            print("candidate not on all conics", q)
    print("qs found", len(qs))
    for q in qs: print("  q=",q, "rational?", q[0][1]==0 and q[1][1]==0)

    # L0 matrix with columns q_i homogenized
    L0=[[qs[k][0] for k in range(3)],
        [qs[k][1] for k in range(3)],
        [ONE,ONE,ONE]]
    L0inv=mat_inv(L0)
    # Q = C(L0^{-1} P')
    def apply_C(v):
        return (kmul(v[1],v[2]), kmul(v[0],v[2]), kmul(v[0],v[1]))
    Qpts=[]
    for p in S:
        v=mat_mulvec(L0inv, pt_h(p))
        w=apply_C(v)
        Qpts.append(h_to_aff(w))
    Qset=set(Qpts)
    print("Q distinct pts", len(Qset))
    # lines of Q
    Qlines=lines_of_pointset(Qpts)
    print("Q lines (>=6 pts):", len(Qlines), [len(v) for v in Qlines.values()])
    Plines=lines_of_pointset(list(ptsA))
    print("P lines (>=6 pts):", len(Plines), [len(v) for v in Plines.values()])
    src=[l for l in Plines]; dst=[l for l in Qlines]
    # fit projectivity D = R^{-T}
    D,mapping=fit_projectivity(src,dst)
    print("D found:", D is not None, "mapping:", mapping)
    if D is not None:
        R0=mat_transpose(mat_inv(D))
        # verify R0 maps P to Q
        mapped=[h_to_aff(mat_mulvec(R0, pt_h(p))) for p in ptsA]
        print("R0 maps P to Q:", set(mapped)==Qset)
        # invert glass jets: apply L0^{-1}, C, R0^{-1}
        def to_K_mat(M): return [[K(x[0],x[1]) for x in row] for row in M]
        Cre=[[K(0),K(0),K(0),K(0),K(1),K(0)],
             [K(0),K(0),K(0),K(1),K(0),K(0)],
             [K(0),K(1),K(0),K(0),K(0),K(0)]]
        R0inv=mat_inv(R0)
        L0invK=to_K_mat(L0inv); R0invK=to_K_mat(R0inv)
        recovered_b={}
        for (p,(s,c)) in jetsG.items():
            jet=(K(p[0].a,p[0].b), K(p[1].a,p[1].b), s, c)
            j1=ch.transform_jet(jet, L0invK)
            j2=ch.transform_quadratic_jet(j1, Cre)
            j3=ch.transform_jet(j2, R0invK)
            recovered_b[(j3[0],j3[1])]=(j3[2],j3[3])
        # compare to truth b_jets
        truth_b={(j[0],j[1]):(j[2],j[3]) for j in b_jets.values()}
        bad=0
        for pt,v in truth_b.items():
            if recovered_b.get(pt)!=v: bad+=1
        print("recovered b-jets:", len(recovered_b), "mismatches vs truth:", bad)
        # build records and compare key_for
        recs=[]
        for pt in points:
            ca=jetsA[pt][1]; cb=recovered_b[pt][1]
            recs.append((pt[0],pt[1],cb-ca))
        import jet_spec
        key_rec=jet_spec.key_for(recs)
        true_records=[(x,y,b_jets[x,y][3]-a_jets[x,y][3]) for x,y in points]
        key_true=jet_spec.key_for(true_records)
        print("key match:", key_rec==key_true)
