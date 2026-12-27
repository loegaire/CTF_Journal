import re, json, hashlib, itertools

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_018.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
j=js[0]['json']
p=j['p']; probes=j['probes']; target=j['target']; sha=j['answer_sha256']
n=17

def conv(k,x,sign):
    # sign=+1: y[i]=sum_j k[j] x[(i-j)%n]; sign=-1: y[i]=sum_j k[j] x[(i+j)%n]  (correlation)
    return [sum(k[j]*x[(i-sign*j)%n] for j in range(n))%p for i in range(n)]

def nullspace(A,p):
    # A list of rows over F_p; return basis of nullspace and rank
    m=len(A); n=len(A[0])
    M=[row[:] for row in A]
    piv=[]; r=0
    for c in range(n):
        pivrow=None
        for i in range(r,m):
            if M[i][c]%p: pivrow=i; break
        if pivrow is None: continue
        M[r],M[pivrow]=M[pivrow],M[r]
        inv=pow(M[r][c],-1,p)
        M[r]=[(v*inv)%p for v in M[r]]
        for i in range(m):
            if i!=r and M[i][c]%p:
                f=M[i][c]
                M[i]=[(M[i][k]-f*M[r][k])%p for k in range(n)]
        piv.append(c); r+=1
        if r==m: break
    free=[c for c in range(n) if c not in piv]
    basis=[]
    for f in free:
        v=[0]*n; v[f]=1
        for i,c in enumerate(piv):
            v[c]=(-M[i][f])%p
        basis.append(v)
    return basis, r

def solve(A,b,p):
    # solve A k = b
    m=len(A); n=len(A[0])
    M=[A[i][:]+[b[i]%p] for i in range(m)]
    piv=[]; r=0
    for c in range(n):
        pivrow=None
        for i in range(r,m):
            if M[i][c]%p: pivrow=i; break
        if pivrow is None: continue
        M[r],M[pivrow]=M[pivrow],M[r]
        inv=pow(M[r][c],-1,p)
        M[r]=[(v*inv)%p for v in M[r]]
        for i in range(m):
            if i!=r and M[i][c]%p:
                f=M[i][c]
                M[i]=[(M[i][k]-f*M[r][k])%p for k in range(n+1)]
        piv.append(c); r+=1
        if r==m: break
    # inconsistency
    for i in range(r,m):
        if all(M[i][c]%p==0 for c in range(n)) and M[i][n]%p: return None,piv
    k=[0]*n
    for i,c in enumerate(piv):
        k[c]=M[i][n]
    return k,piv

for sign in (1,-1):
    A=[]; b=[]
    for x,y in probes:
        for i in range(n):
            A.append([x[(i-sign*j)%n] for j in range(n)])
            b.append(y[i])
    k,piv=solve(A,b,p)
    print("sign",sign,"rank",len(piv),"solvable",k is not None)
    if k is not None:
        print("k",k)
        # verify all probes
        ok=all(conv(k,x,sign)==[v%p for v in y] for x,y in probes)
        print("verify probes",ok)
        # invert convolution for targets
        for ti,t in enumerate(target):
            A2=[[t[(i-sign*j)%n] for j in range(n)] for i in range(n)] # oops solve for x given y: y_i=sum_j k[j] x[(i-sign j)]
            # build matrix M[i][c] = coeff of x[c]
            M=[[0]*n for _ in range(n)]
            for i in range(n):
                for jj in range(n):
                    c=(i-sign*jj)%n
                    M[i][c]=(M[i][c]+k[jj])%p
            xhat,piv2=solve(M,t,p)
            print("target",ti,"solvable",xhat is not None,"rank",len(piv2))
            if xhat is not None:
                print(" x",xhat)
                bs=bytes(xhat)
                print(" bytes",bs)
