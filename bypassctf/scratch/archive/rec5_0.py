import json, random, hashlib, itertools
d=json.load(open('scratch/archive/folio05.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
p=o['p']; obs=o['observations']; want=o['answer_sha256']
print('p',p,'n',len(obs),'sha',want)
xs=[a for a,b in obs]; ys=[b for a,b in obs]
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
def ev(coef,x,p):
    v=0
    for a in reversed(coef): v=(v*x+a)%p
    return v
random.seed(0)
found=None
for trial in range(20000):
    sub=random.sample(range(len(obs)),9)
    if len(set(xs[i] for i in sub))<9: continue
    A=[[pow(xs[i],k,p) for k in range(9)] for i in sub]
    b=[(ys[i]-pow(xs[i],9,p))%p for i in sub]
    sol=solvefl(A,b,p)
    if sol is None: continue
    coef=sol+[1]
    good=sum(ev(coef,x,p)==y%p for x,y in obs)
    if good>=22:
        roots=[x for x in range(p) if ev(coef,x,p)==0]
        print('trial',trial,'good',good,'coef',coef,'roots',roots)
        if len(roots)==9:
            found=(coef,roots); break
print('found',found)
if found:
    coef,roots=found
    roots_sorted=sorted(roots)
    ans=','.join(map(str,roots_sorted))
    print('ANSWER',ans)
    print('sha',hashlib.sha256(ans.encode()).hexdigest(),'want',want)
    open('scratch/archive/rec5_0_answer.txt','w').write(ans)
