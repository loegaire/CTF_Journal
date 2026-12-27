import sys, json, math, time
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
from fpylll import IntegerMatrix, LLL, BKZ, GSO
import numpy as np

d=json.load(open('syn.json')); tr=json.load(open('syn_truth.json'))
zs=tr['zs']; H=tr['H']

def rref(M,q):
    M=[row[:] for row in M]; n=len(M); m=len(M[0]); r=0
    for c in range(m):
        p=next((i for i in range(r,n) if M[i][c]%q),None)
        if p is None: continue
        M[r],M[p]=M[p],M[r]; inv=pow(M[r][c],-1,q); M[r]=[(v*inv)%q for v in M[r]]
        for i in range(n):
            if i!=r and M[i][c]%q:
                f=M[i][c]; M[i]=[(a-f*b)%q for a,b in zip(M[i],M[r])]
        r+=1
    return M[:r]

def qary_lll(basis,q,n):
    """basis: list of rows mod q. Lattice = {v in Z^n : v mod q in span_q(basis)}.
       Returns list of reduced rows (ints)."""
    rows=len(basis)
    Bm=IntegerMatrix(rows+n, n)
    for i,row in enumerate(basis):
        for j in range(n): Bm[i,j]=int(row[j]%q)
    for i in range(n): Bm[rows+i,i]=q
    LLL.reduction(Bm)
    return [[Bm[i,j] for j in range(n)] for i in range(rows+n)]

def load_field(idx, src):
    if src=='syn': dd,rows=d['captures'][idx]
    else:
        D=json.load(open('extracted/recovered_signal.json')); dd,rows=D['captures'][idx]
    q=dd
    ts=[r[0] for r in rows]
    order=sorted(range(len(rows)), key=lambda i:ts[i])
    rows=[rows[i] for i in order]; ts=[rows[i][0] for i in range(len(rows))]
    A=[[r[2][k] for k in range(38)] for r in rows]
    G=[r[1] for r in rows]; B=[[r[3][k] for k in range(6)] for r in rows]
    Ap=[[(A[i][k]*pow(G[i],-1,q))%q for k in range(38)] for i in range(len(rows))]
    Bp=[[(B[i][k]*pow(G[i],-1,q))%q for k in range(6)] for i in range(len(rows))]
    # quotient col(Q6): B'_i columns mod col(A'_i). Solve X Ap = Bp for X (38x6), Q6 = Bp - Ap X
    M=rref([[Ap[i][k] for i in range(len(rows))] for k in range(38)],q)  # col basis, RREF
    # express each Bp col in basis M (M is 38x132 rref with pivots on first 38 cols likely)
    piv=[]
    r=0
    for c in range(132):
        if r<38 and M[r][c]%q: piv.append(c); r+=1
    X=[[0]*6 for _ in range(38)]
    # build system M X = Bp: since M rref rows correspond to pivots cols
    # solve by Gaussian elimination on augmented [M | Bp]
    aug=[M[i][:]+Bp[i][:] for i in range(38)]
    n=38; m=132
    r=0; pivc=[]
    for c in range(m):
        p=next((i for i in range(r,n) if aug[i][c]%q),None)
        if p is None: continue
        aug[r],aug[p]=aug[p],aug[r]; inv=pow(aug[r][c],-1,q); aug[r]=[(v*inv)%q for v in aug[r]]
        for i in range(n):
            if i!=r and aug[i][c]%q:
                f=aug[i][c]; aug[i]=[(a-f*b)%q for a,b in zip(aug[i],aug[r])]
        pivc.append(c); r+=1
    for j in range(6):
        for i in range(r):
            c=pivc[i]; X[c][j]=aug[i][m+j]
    # any nonzero rows beyond r: inconsistent -> assert
    for i in range(r,38):
        assert all(v%q==0 for v in aug[i][m:]), "inconsistent quotient system"
    Q6=[[(Bp[i][c]-sum(Ap[i][k]*X[k][c] for k in range(38)))%q for i in range(len(rows))] for c in range(6)]
    return q,rows,ts,Ap,Bp,Q6

def mixed_lll(Q, q, n):
    """D = preimage of Q (mod q) intersected with Lambda_Q = Z^n + qZ^n.
       Basis rows: [Q ; qI]. Short vectors of this: combos aQ + qm.
       (a-space vectors a with small aQ+qm == ambiguity reps.)"""
    rows=len(Q)
    Bm=IntegerMatrix(rows+n, n)
    for i,row in enumerate(Q):
        for j in range(n): Bm[i,j]=int(row[j]%q)
    for i in range(n): Bm[rows+i,i]=q
    LLL.reduction(Bm)
    return [[Bm[i,j] for j in range(n)] for i in range(rows+n)]

def load_Horder(src, ts):
    if src=='syn': return [tr['H'][t] for t in ts]
    return None

def analyze(idx, src):
    q,rows,ts,Ap,Bp,Q6=load_field(idx,src)
    n=len(rows)
    t0=time.time()
    L=qary_lll(Q6,q,n)
    norms=sorted(round(math.sqrt(sum(x*x for x in v)),1) for v in L)
    Ht=load_Horder(src,ts)
    zcols=[[Ht[i][c] for i in range(n)] for c in range(6)]
    zset={tuple(v%q for v in c) for c in zcols}
    found=[round(math.sqrt(sum(x*x for x in v)),1) for v in L if tuple(x%q for x in v) in zset]
    below=[round(math.sqrt(sum(x*x for x in v)),1) for v in L if sum(x*x for x in v)<=10000]
    print(f"[{src} f{idx}] q={q} n={n} LLL {time.time()-t0:.1f}s  smallest norms {norms[:10]}")
    print(f"   #norms<=100: {len(below)}  z-cols in LLL: {len(found)} {found}")
    if Ht is not None:
        D=mixed_lll(Q6,q,n)
        # f_D(v) = min over q-shifts of ||v mod q-shift||
        def fd(v):
            best=1e18
            for m in v:
                w=[a-m*q for a in v]
                w=[x - q*round(x/q) for x in w]
                best=min(best, sum(x*x for x in w))
            return math.sqrt(best)
        # the true ambiguity vectors: z_i mod <z_c>= z_i - <z_i,z_c>/<z_c,z_c> z_c
        tD=[]
        for a in range(6):
            best=1e18; vec=None
            for b in range(6):
                if a==b: continue
                v=[zcols[a][i]-(zcols[a][j]*zcols[b][j] for j in range(n)).__iter__().__next__()*0 for i in range(n)]
            # skip; compute directly
        print("   (mixed LLL basis norms):", sorted(round(math.sqrt(sum(x*x for x in v)),1) for v in D)[:12])
    return L, Q6, q, ts, Ht

if __name__=="__main__":
    src=sys.argv[1] if len(sys.argv)>1 else 'syn'
    idx=int(sys.argv[2]) if len(sys.argv)>2 else 0
    analyze(idx,src)
