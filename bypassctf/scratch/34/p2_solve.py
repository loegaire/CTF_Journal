import json, hashlib
p=65537
r=json.load(open('/home/thinh/ctf/bypassctf/scratch/34/records/seq1_rec1.json'))
obs=r['observations'][0]['json']
shares=obs['shares']; target=obs['answer_sha256']
pts=[]
for A,B,C in shares:
    xs=[x for x in range(1,101) if (x*x+17*x+9)%p==A and (x*x*x+3*x)%p==B]
    assert len(xs)==1
    pts.append((xs[0], C))
xs_all=[x for x,_ in pts]
assert len(set(xs_all))==40

def pow_mod(x,n): return pow(x,n,p)

def solve_mod(A,b):
    # A list of rows (m x n), b length m; returns solution or None
    m=len(A); n=len(A[0])
    M=[row[:]+[b[i]%p] for i,row in enumerate(A)]
    piv=[]
    row=0
    for col in range(n):
        sel=None
        for i in range(row,m):
            if M[i][col]%p: sel=i; break
        if sel is None: continue
        M[row],M[sel]=M[sel],M[row]
        inv=pow(M[row][col],p-2,p)
        M[row]=[(v*inv)%p for v in M[row]]
        for i in range(m):
            if i!=row and M[i][col]%p:
                f=M[i][col]
                M[i]=[(M[i][j]-f*M[row][j])%p for j in range(n+1)]
        piv.append(col); row+=1
        if row==m: break
    # check consistency
    for i in range(row,m):
        if all(v%p==0 for v in M[i][:n]) and M[i][n]%p!=0:
            return None
    if len(piv)<n:
        # free variables -> not unique
        return None
    sol=[0]*n
    for i,col in enumerate(piv):
        sol[col]=M[i][n]%p
    return sol

def try_bw(e):
    k=12
    degQ=k-1+e # <=20
    # unknowns: q0..q_degQ, e0..e_{e-1} (E monic x^e)
    nunk=degQ+1+e
    A=[]; b=[]
    for x,y in pts:
        row=[pow(x,j,p) for j in range(degQ+1)] + [(-y*pow(x,j,p))%p for j in range(e)]
        rhs=(y*pow(x,e,p))%p
        A.append(row); b.append(rhs)
    return solve_mod(A,b), degQ, e

sol=None
for e in range(0,12):
    res,degQ,ee=try_bw(e)
    if res is not None:
        print('BW solved with e=',e)
        sol=res; e_used=e; break
if sol is None:
    print('no BW solution'); raise SystemExit
degQ=11+e_used
q=sol[:degQ+1]
ecoef=sol[degQ+1:]+[1]  # E constant-first, leading coeff 1 at degree e
# multiply/divide: use polynomial long division over F_p; Q = E * f
def poly_div(Q,E):
    Q=Q[:]
    degE=len(E)-1
    assert E[-1]==1
    degQ=len(Q)-1
    f=[0]*(degQ-degE+1)
    for i in range(degQ,degE-1,-1):
        c=Q[i]%p
        f[i-degE]=c
        for j in range(degE+1):
            Q[i-degE+j]=(Q[i-degE+j]-c*E[j])%p
    assert all(v%p==0 for v in Q)
    return f
f=poly_div(q,ecoef)
print('f degree',len(f)-1,'coeffs:',f)
# verify inliers
inl=sum(1 for x,y in pts if sum(c*pow(x,j,p) for j,c in enumerate(f))%p==y)
print('inliers',inl,'/40')
ans=','.join(str(c) for c in f)
print('ANSWER2:',ans)
print('sha256',hashlib.sha256(ans.encode()).hexdigest())
print('target',target)
print('MATCH',hashlib.sha256(ans.encode()).hexdigest()==target)
# other candidate formatting? leading zeros trimmed etc.
