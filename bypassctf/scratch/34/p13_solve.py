import json, collections, itertools
r=json.load(open('records/seq13_rec1.json')); o=r['observations'][0]['json']
p=o['modulus']; deg=o['degree_each']; rows=o['rows']
surv=[(row['x'],row['unordered_pair'][0],row['unordered_pair'][1]) for row in rows if row['unordered_pair'] is not None]
print('survivors',len(surv),'erasures',sum(1 for row in rows if row['unordered_pair'] is None))

def solve_mod(A,b,p):
    m=len(A); n=len(A[0])
    M=[[A[i][j]%p for j in range(n)]+[b[i]%p] for i in range(m)]
    row=0; piv=[]
    for col in range(n):
        sel=None
        for i in range(row,m):
            if M[i][col]%p: sel=i; break
        if sel is None: continue
        M[row],M[sel]=M[sel],M[row]
        inv=pow(M[row][col],p-2,p); M[row]=[(v*inv)%p for v in M[row]]
        for i in range(m):
            if i!=row and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[row][j])%p for j in range(n+1)]
        piv.append(col); row+=1
        if row==m: break
    for i in range(row,m):
        if all(v%p==0 for v in M[i][:n]) and M[i][n]%p!=0: return None
    if len(piv)<n: return None
    sol=[0]*n
    for i,col in enumerate(piv): sol[col]=M[i][n]%p
    return sol

def bw(xs, ys, k, e, p):
    # find poly deg <= k-1 with <=e errors among (xs,ys)
    degQ=k-1+e
    nunk=degQ+1+e
    A=[]; b=[]
    for x,y in zip(xs,ys):
        row=[pow(x,j,p) for j in range(degQ+1)]+[(-y*pow(x,j,p))%p for j in range(e)]
        A.append(row); b.append((y*pow(x,e,p))%p)
    sol=solve_mod(A,b,p)
    if sol is None: return None
    q=sol[:degQ+1]; ecoef=sol[degQ+1:]+[1]
    # divide Q by E
    Q=q[:]
    f=[0]*(degQ-e+1)
    for i in range(degQ,e-1,-1):
        c=Q[i]%p; f[i-e]=c
        for j in range(e+1): Q[i-e+j]=(Q[i-e+j]-c*ecoef[j])%p
    assert all(v%p==0 for v in Q)
    return f

xs=[x for x,a,b in surv]
ss=[(a+b)%p for x,a,b in surv]
qs=[(a*b)%p for x,a,b in surv]
S=bw(xs,ss,deg+1,o['bad_pairs'],p)
P=bw(xs,qs,2*deg+1,o['bad_pairs'],p)
print('S',S)
print('P',P)
def ev(c,x): return sum(co*pow(x,j,p) for j,co in enumerate(c))%p
inS=sum(ev(S,x)==s for x,s in zip(xs,ss)); inP=sum(ev(P,x)==q for x,q in zip(xs,qs))
print('inliers S',inS,'P',inP,'expected',len(surv)-o['bad_pairs'])
assert inS==inP==len(surv)-o['bad_pairs']
# sqrt mod p (Tonelli-Shanks)
def modsqrt(a,p):
    a%=p
    if a==0: return 0
    if pow(a,(p-1)//2,p)!=1: return None
    q=p-1; s=0
    while q%2==0: q//=2; s+=1
    z=2
    while pow(z,(p-1)//2,p)!=p-1: z+=1
    m=s; c=pow(z,q,p); t=pow(a,q,p); r=pow(a,(q+1)//2,p)
    while t!=1:
        i=1; t2=t*t%p
        while t2!=1: t2=t2*t2%p; i+=1
        b=pow(c,1<<(m-i-1),p)
        m=i; c=b*b%p; t=t*c%p; r=r*b%p
    return r
# roots at each survivor
rootinfo=[]
for x,a,b in surv:
    s=ev(S,x); q=ev(P,x); disc=(s*s-4*q)%p; rt=modsqrt(disc,p)
    if rt is None:
        roots=None
    else:
        inv2=(p+1)//2
        roots=((s+rt)*inv2%p,(s-rt)*inv2%p)
    rootinfo.append((x,a,b,roots))
print('num QR roots among survivors',sum(1 for x,a,b,rt in rootinfo if rt is not None))
# branch interpolation: pick 8 x with distinct roots (rt[0]!=rt[1])
cand_x=[(x,rt) for x,a,b,rt in rootinfo if rt is not None and rt[0]!=rt[1]]
print('usable x with distinct roots',len(cand_x))
def interp(pts):
    n=len(pts)
    A=[[pow(x,j,p) for j in range(deg+1)] for x,y in pts]; b=[y for x,y in pts]
    return solve_mod(A,b,p)
sols=set()
for xsel in itertools.combinations(cand_x[:9],8):
    xs8=[x for x,_ in xsel]
    for choice in itertools.product([0,1], repeat=8):
        pts=[(x, rt[choice[i]]) for i,(x,rt) in enumerate(xsel)]
        co=interp(pts)
        if co is None: continue
        # count x where poly matches one of roots
        agree=0; total=0
        for x,a,b,rt in rootinfo:
            if rt is None: continue
            total+=1
            if ev(co,x) in rt: agree+=1
        if agree==total:
            sols.add(tuple(co))
print('candidate polys matching all root sets:',len(sols))
for co in sols: print(' ',co)
