import json, hashlib
d=json.load(open('scratch/archive/folio17.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
p=o['p']; probes=o['probes']; target=o['target']; want=o['answer_sha256']
print('p',p,'probes',len(probes),'probe lens',len(probes[0][0]),len(probes[0][1]),'target',len(target),'sha',want)
# build linear equations for [a,b,S0]
A=[]; bb=[]
for xs,ys in probes:
    A.append([xs[0]%p,1,1]); bb.append(ys[0]%p)
    # y1 = a*x1 + b + 3*S0 + 5*x0 + y0
    A.append([xs[1]%p,1,3]); bb.append((ys[1]-5*xs[0]-ys[0])%p)
# also maybe further equations nonlinear in a? only first two steps linear in a,b,S0; enough
def solve(A,b,p):
    N=len(A); M=[[A[i][j]%p for j in range(N)]+[b[i]%p] for i in range(N)]
    for col in range(N):
        pv=next((i for i in range(col,N) if M[i][col]%p),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,p); M[col]=[(v*inv)%p for v in M[col]]
        for i in range(N):
            if i!=col and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%p for j in range(N+1)]
    return [M[i][N] for i in range(N)]
# select 3 independent equations
found=None
import itertools
for sub in itertools.combinations(range(len(A)),3):
    sol=solve([A[i] for i in sub],[bb[i] for i in sub],p)
    if sol is None: continue
    a,b,S0=sol
    if a==0 or b==0: continue
    ok=True
    for xs,ys in probes:
        S=S0
        for x,y in zip(xs,ys):
            if (a*x+b+S)%p != y%p: ok=False; break
            S=(3*S+5*x+y)%p
        if not ok: break
    if ok:
        print('FOUND a,b,S0',a,b,S0); found=(a,b,S0); break
print('found',found)
if found:
    a,b,S0=found
    # invert target
    S=S0; xs=[]
    for y in target:
        x=(y-b-S)*pow(a,-1,p)%p
        xs.append(x)
        S=(3*S+5*x+y)%p
    print('recovered xs',xs)
    for conv in ['direct','mod256']:
        try:
            bs=bytes(xs) if conv=='direct' else bytes(x%256 for x in xs)
            print(conv,bs,hashlib.sha256(bs).hexdigest()==want)
            if hashlib.sha256(bs).hexdigest()==want:
                open('scratch/archive/rec17_0_answer.txt','wb').write(bs)
        except Exception as e: print('conv err',e)
