import re, json, random, hashlib
from collections import Counter

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_034.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
p=j['p']; probes=j['probes']; target=j['target']; sha=j['answer_sha256']
print("p",p,"nprobes",len(probes),"target len",len(target))

def solve_mod(A,b,p):
    m=len(A); n=len(A[0])
    M=[[A[i][c]%p for c in range(n)]+[b[i]%p] for i in range(m)]
    piv=[]; r=0
    for c in range(n):
        pr=None
        for i in range(r,m):
            if M[i][c]%p: pr=i; break
        if pr is None: continue
        M[r],M[pr]=M[pr],M[r]
        inv=pow(M[r][c],-1,p)
        M[r]=[(v*inv)%p for v in M[r]]
        for i in range(m):
            if i!=r and M[i][c]%p:
                f=M[i][c]
                M[i]=[(M[i][k]-f*M[r][k])%p for k in range(n+1)]
        piv.append(c); r+=1
    for i in range(r,m):
        if all(M[i][c]%p==0 for c in range(n)) and M[i][n]%p: return None
    if len(piv)<n: return None
    sol=[0]*n
    for i,c in enumerate(piv): sol[c]=M[i][n]
    return sol

rng=random.Random(1234)
A_mat=[]; b_vec=[]
for k in range(6):
    rows=[[ (x[c]%p) for c in range(6)]+[1] for x,y in probes]
    rhs=[y[k]%p for x,y in probes]
    best=None; seen=Counter()
    for it in range(5000):
        idx=rng.sample(range(len(probes)),7)
        sol=solve_mod([rows[i] for i in idx],[rhs[i] for i in idx],p)
        if sol is None: continue
        cnt=sum(1 for i in range(len(probes)) if sum(sol[c]*rows[i][c] for c in range(7))%p==rhs[i])
        t=tuple(sol)
        seen[t]+=1
        if best is None or cnt>best[0]: best=(cnt,sol,it)
        if cnt>=25: break
    if best is None: print("coord",k,"no model found!"); continue
    cnt,sol,it=best
    print("coord",k,"best matches",cnt,"it",it,"sol",sol)
    # any other models with cnt>=25?
    alt=[(cnt2,t) for t,cnt2 in seen.items() if cnt2>=25 and tuple(t)!=tuple(sol)]
    if alt: print("  alt models",len(alt))
    A_mat.append(sol[:6]); b_vec.append(sol[6])
print("A=",A_mat,"b=",b_vec)
# counts of errors
errs=[]
for pi,(x,y) in enumerate(probes):
    for k in range(6):
        pred=sum(A_mat[k][c]*x[c] for c in range(6))+b_vec[k]
        if pred%p != y[k]%p: errs.append((pi,k))
print("total errors",len(errs),"errs",errs)
print("probes with errors",Counter(pi for pi,k in errs))
# invert matrix A mod p
def mat_inv_mod(A,p):
    n=len(A)
    M=[[A[i][c]%p for c in range(n)]+[1 if i==c else 0 for c in range(n)] for i in range(n)]
    for c in range(n):
        pr=None
        for i in range(c,n):
            if M[i][c]%p: pr=i; break
        if pr is None: return None
        M[c],M[pr]=M[pr],M[c]
        inv=pow(M[c][c],-1,p)
        M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]
                M[i]=[(M[i][k]-f*M[c][k])%p for k in range(2*n)]
    return [row[n:] for row in M]
Ainv=mat_inv_mod(A_mat,p)
print("Ainv",Ainv)
# invert targets
vals=[]
for y in target:
    yb=[(y[k]-b_vec[k])%p for k in range(6)]
    x=[sum(Ainv[i][c]*yb[c] for c in range(6))%p for i in range(6)]
    print("target",y,"-> source",x)
    vals.extend(x)
print("vals",vals)
print("any >255",[v for v in vals if v>255])
# terminal zero cells padding: strip trailing zeros
while vals and vals[-1]==0: vals.pop()
bs=bytes(vals)
print("bytes",bs)
print("decoded",bs.decode('ascii',errors='replace'))
print("sha match",hashlib.sha256(bs).hexdigest()==sha)
# try without stripping, or with padding zeros kept
for name,cand in [('strip',bs),('full',bytes(vals+[0]*0))]:
    pass
