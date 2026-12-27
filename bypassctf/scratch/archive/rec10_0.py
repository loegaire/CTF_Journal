import json, random, hashlib, itertools
d=json.load(open('scratch/archive/folio10.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
p=o['p']; probes=o['probes']; want=o['answer_sha256']
print('p',p,'probes',len(probes),'sha',want)
pairs=[(i,j) for i in range(7) for j in range(i+1,7)]
print('pairs',pairs,len(pairs))
def feats(x):
    # constant + 7 linear + 21 pairwise
    return [1]+list(x)+[x[i]*x[j]%p for i,j in pairs]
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
def pred(coef,x):
    fs=feats(x)
    return sum(coef[k]*fs[k] for k in range(29))%p
random.seed(0)
found=None
for trial in range(20000):
    sub=random.sample(range(len(probes)),29)
    A=[feats(probes[i][0]) for i in sub]
    b=[probes[i][1]%p for i in sub]
    coef=solvefl(A,b,p)
    if coef is None: continue
    good=sum(1 for x,y in probes if pred(coef,x)==y%p)
    if good>=82:
        nz=sum(1 for v in coef[8:] if v%p!=0)
        print('trial',trial,'good',good,'nonzero cross',nz,'coef',coef)
        if nz==8:
            found=coef; break
print('found',found)
if found:
    ans=','.join(str(v%p) for v in found)
    print('ANSWER',ans)
    print('sha',hashlib.sha256(ans.encode()).hexdigest(),'want',want,'match',hashlib.sha256(ans.encode()).hexdigest()==want)
    open('scratch/archive/rec10_0_answer.txt','w').write(ans)
