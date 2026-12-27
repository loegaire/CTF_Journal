import json, itertools
rec=json.load(open('scratch/ch32/page09.json'))
p=rec['observations']['p']; probes=rec['observations']['probes']; steps=rec['observations']['steps']; targets=rec['observations']['target']
INF=p  # 257

def nullspace_3x4(rows,p):
    M=[[v%p for v in r] for r in rows]
    pivots=[]; r=0
    for c in range(4):
        piv=next((i for i in range(r,3) if M[i][c]%p),None)
        if piv is None: continue
        M[r],M[piv]=M[piv],M[r]
        inv=pow(M[r][c],-1,p); M[r]=[(v*inv)%p for v in M[r]]
        for i in range(3):
            if i!=r and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[r][j])%p for j in range(4)]
        pivots.append(c); r+=1
    if r<3: return None
    free=[c for c in range(4) if c not in pivots]
    if len(free)!=1: return None
    fcol=free[0]; v=[0]*4; v[fcol]=1
    for i,c in enumerate(pivots):
        v[c]=(-M[i][fcol])%p
    return v

def apply_mob(M,x,p):
    a,b,c,d=M; INF=p
    if x==INF:
        if c%p==0: return INF
        return a*pow(c,-1,p)%p
    den=(c*x+d)%p
    if den==0: return INF
    return (a*x+b)%p*pow(den,-1,p)%p

def mob_eq_rows(x,y,p):
    # a x + b - y*(c x + d)=0 ; for infinity y: c x + d =0 is y=inf
    # handle x=inf: a - y*c =0 ; y=inf: c*x+d=0
    if x==INF and y==INF:
        return [0,0,1,0]
    if x==INF:
        return [1,0,-y%p,0]
    if y==INF:
        return [0,0,x%p,1]
    return [x%p,1,(-y*x)%p,(-y)%p]

def find_mob(sub):
    rows=[mob_eq_rows(probes[i][0],probes[i][1],p) for i in sub]
    return nullspace_3x4(rows,p)

cands=[]
for sub in itertools.combinations(range(len(probes)),3):
    M=find_mob(sub)
    if M is None: continue
    a,b,c,d=M
    if (a*d-b*c)%p==0: continue
    good=[i for i,(x,y) in enumerate(probes) if apply_mob(M,x,p)==y]
    if len(good)==10:
        cands.append((M,good))
print('cands',len(cands))
# dedupe
uniq=[]
for M,good in cands:
    if M not in [u[0] for u in uniq]: uniq.append((M,good))
print('uniq',len(uniq))
M,good=uniq[0]
print('M',M,'good',good)

def matmul(X,Y,p):
    return [[sum(X[i][k]*Y[k][j] for k in range(2))%p for j in range(2)] for i in range(2)]
def matpow(X,e,p):
    R=[[1,0],[0,1]]
    while e:
        if e&1: R=matmul(R,X,p)
        X=matmul(X,X,p); e>>=1
    return R
a,b,c,d=M
Mat=[[a,b],[c,d]]
Me=matpow(Mat,steps,p)
# note: matrix scaling doesn't matter
print('Me',Me)
res=[apply_mob([Me[0][0],Me[0][1],Me[1][0],Me[1][1]],x,p) for x in targets]
print('res',res)
# sanity apply small steps direct
print('targets',targets)
open('scratch/ch32/result09.txt','w').write(json.dumps(res,separators=(',',':')))
