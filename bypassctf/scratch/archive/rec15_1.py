import json, random, hashlib, itertools
d=json.load(open('scratch/archive/folio15.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
mod=o['modulus']; probes=o['probes']; target=o['target']; want=o['answer_sha256']
print('mod',mod,'probes',len(probes),'target blocks',len(target),'sha',want)
n=6
def solve_ring(A,b,m):
    N=len(A); M=[[A[i][j]%m for j in range(N)]+[b[i]%m] for i in range(N)]
    for col in range(N):
        pv=None
        for i in range(col,N):
            if M[i][col]%2==1: pv=i; break
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,m); M[col]=[(v*inv)%m for v in M[col]]
        for i in range(N):
            if i!=col and M[i][col]%m:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%m for j in range(N+1)]
    return [M[i][N] for i in range(N)]
random.seed(0)
# per output row r: unknowns 6 weights + bias =7
Mrows=[]; brows=[]
for r in range(n):
    best=(0,None)
    for trial in range(2000):
        ids=random.sample(range(len(probes)),7)
        A=[[probes[i][0][j]%mod for j in range(n)]+[1] for i in ids]
        b=[probes[i][1][r]%mod for i in ids]
        sol=solve_ring(A,b,mod)
        if sol is None: continue
        good=sum(1 for x,y in probes if (sum(sol[j]*x[j] for j in range(n))+sol[n])%mod==y[r]%mod)
        if good>best[0]: best=(good,sol)
        if good>=len(probes)-4: break
    print('row',r,'best good',best[0],'of',len(probes),'coef',best[1])
    Mrows.append(best[1][:n]); brows.append(best[1][n])
# total mismatched cells
mis=[]
for pi,(x,y) in enumerate(probes):
    for r in range(n):
        if (sum(Mrows[r][j]*x[j] for j in range(n))+brows[r])%mod != y[r]%mod:
            mis.append((pi,r))
print('total mismatched cells',len(mis),mis)
# invert M mod 65536
def invmat(A,m):
    N=len(A); W=[[A[i][j]%m for j in range(N)]+[1 if i==j else 0 for j in range(N)] for i in range(N)]
    for col in range(N):
        pv=None
        for i in range(col,N):
            if W[i][col]%2==1: pv=i; break
        if pv is None: return None
        W[col],W[pv]=W[pv],W[col]
        inv=pow(W[col][col],-1,m); W[col]=[(v*inv)%m for v in W[col]]
        for i in range(N):
            if i!=col and W[i][col]%m:
                f=W[i][col]; W[i]=[(W[i][j]-f*W[col][j])%m for j in range(2*N)]
    return [row[N:] for row in W]
Mi=invmat(Mrows,mod)
print('M invertible',Mi is not None)
if Mi is not None:
    # decrypt targets: y blocks -> x = M^-1(y-b)
    recovered=[]
    for block in target:
        yb=[(block[r]-brows[r])%mod for r in range(n)]
        x=[sum(Mi[r][j]*yb[j] for j in range(n))%mod for r in range(n)]
        recovered.append(x)
    print('recovered blocks',recovered)
    # big-endian 16-bit words to bytes
    bs=b''.join(v.to_bytes(2,'big') for block in recovered for v in block)
    print('bytes',bs)
    print('ascii',bs.decode('latin1'))
    print('sha',hashlib.sha256(bs).hexdigest(),'want',want,'match',hashlib.sha256(bs).hexdigest()==want)
    if hashlib.sha256(bs).hexdigest()==want:
        open('scratch/archive/rec15_1_answer.txt','wb').write(bs)
