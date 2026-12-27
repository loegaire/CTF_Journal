import json, random, hashlib, itertools
d=json.load(open('scratch/archive/folio01.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
p=o['p']; probes=o['probes']; target=o['target']; want=o['answer_sha256']; n=len(probes[0][0]); print('n',n,'nprobes',len(probes),'target rows',len(target),'sha',want)
def solvefl(A,b,p):
    N=len(A); M=[A[i][:]+[b[i]%p] for i in range(N)]
    for col in range(N):
        pv=next((i for i in range(col,N) if M[i][col]%p),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,p); M[col]=[(v*inv)%p for v in M[col]]
        for i in range(N):
            if i!=col and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%p for j in range(N+1)]
    return [M[i][N] for i in range(N)]
def fit_affine(pairs,p,n):
    # pairs list (x,y); returns M (n x n), b (n)
    M=[[0]*n for _ in range(n)]; b=[0]*n
    for out in range(n):
        best=(0,None)
        for trial in range(2000):
            sub=random.sample(range(len(pairs)),n+1)
            A=[[pairs[i][0][j]%p for j in range(n)]+[1] for i in sub]
            B=[pairs[i][1][out]%p for i in sub]
            sol=solvefl(A,B,p)
            if sol is None: continue
            good=sum(1 for x,y in pairs if (sum(sol[j]*x[j] for j in range(n))+sol[n])%p==y[out]%p)
            if good>best[0]: best=(good,sol)
            if good>=len(pairs)-5: break
        coef=best[1]
        assert coef is not None, out
        M[out]=coef[:n]; b[out]=coef[n]
        print('out',out,'good',best[0],'of',len(pairs),'coef',coef)
    return M,b
random.seed(0)
pairs=[(x,y) for x,y in probes]
M,b=fit_affine(pairs,p,n)
# count bad cells
# invert affine: y = M x + b => x = M^-1 (y-b)
def invmat(A):
    n=len(A); W=[row[:]+[1 if i==j else 0 for j in range(n)] for i,row in enumerate(A)]
    for col in range(n):
        pv=next((i for i in range(col,n) if W[i][col]%p),None); assert pv is not None
        W[col],W[pv]=W[pv],W[col]
        inv=pow(W[col][col],-1,p); W[col]=[(v*inv)%p for v in W[col]]
        for i in range(n):
            if i!=col and W[i][col]%p:
                f=W[i][col]; W[i]=[(W[i][j]-f*W[col][j])%p for j in range(2*n)]
    return [row[n:] for row in W]
Mi=invmat(M)
def inv_affine(y):
    yb=[(y[i]-b[i])%p for i in range(n)]
    return [sum(Mi[i][j]*yb[j] for j in range(n))%p for i in range(n)]
def fwd(x): return [(sum(M[i][j]*x[j] for j in range(n))+b[i])%p for i in range(n)]
# candidate strings from target: try inverse applied to each row, or forward
def try_candidates(vals_rows,label):
    flat=[v for row in vals_rows for v in row]
    variants={
      'flat_mod256': bytes([v%256 for v in flat]),
      'flat_direct': bytes([v for v in flat if v<=255]) if all(v<=255 for v in flat) else None,
      'flat_pad_drop0': bytes([v%256 for v in flat]).rstrip(b'\x00'),
    }
    # also column major
    trans=[[vals_rows[r][cc] for r in range(len(vals_rows))] for cc in range(len(vals_rows[0]))]
    flatten_col=[v for row in trans for v in row]
    variants['col_mod256']=bytes([v%256 for v in flatten_col])
    variants['col_drop0']=bytes([v%256 for v in flatten_col]).rstrip(b'\x00')
    ones=[v for v in flat if v!=0]
    variants['ones_mod256']=bytes([v%256 for v in ones])
    for name,bs in variants.items():
        if bs is None: continue
        print(label,name,'sha',hashlib.sha256(bs).hexdigest(),'match',hashlib.sha256(bs).hexdigest()==want,'repr',bs[:80])
        # also stripped trailing zeros
        bs2=bs.rstrip(b'\x00')
        if bs2!=bs:
            print('   stripped',hashlib.sha256(bs2).hexdigest()==want,repr(bs2[:80]))
# target interpretation A: target rows are exports y -> recover x = inv_affine(y)
t_rows=[inv_affine(row) for row in target]
print('recovered target rows inv',t_rows)
try_candidates(t_rows,'inv_target')
# target interpretation B: target rows are inputs x -> exports = fwd(x)
t_rows2=[fwd(row) for row in target]
try_candidates(t_rows2,'fwd_target')
