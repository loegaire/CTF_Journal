import json, itertools, hashlib
d=json.load(open('scratch/archive/folio14.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
p=o['p']; probes=o['probes']; target=o['target']; want=o['answer_sha256']
INF=p
print('p',p,'probes',len(probes),'target',len(target),'sha',want)
def nullspace_3x4(rows,p):
    M=[[v%p for v in r] for r in rows]; piv=[]; r=0
    for cc in range(4):
        pv=next((i for i in range(r,3) if M[i][cc]%p),None)
        if pv is None: continue
        M[r],M[pv]=M[pv],M[r]
        inv=pow(M[r][cc],-1,p); M[r]=[(v*inv)%p for v in M[r]]
        for i in range(3):
            if i!=r and M[i][cc]%p:
                f=M[i][cc]; M[i]=[(M[i][j]-f*M[r][j])%p for j in range(4)]
        piv.append(cc); r+=1
    if r<3: return None
    free=[cc for cc in range(4) if cc not in piv]
    if len(free)!=1: return None
    fc=free[0]; v=[0]*4; v[fc]=1
    for i,cc in enumerate(piv): v[cc]=(-M[i][fc])%p
    return v
def apply_mob(M,x,p):
    a,b,cc,dd=M; INF=p
    if x==INF:
        if cc%p==0: return INF
        return a*pow(cc,-1,p)%p
    den=(cc*x+dd)%p
    if den==0: return INF
    return (a*x+b)%p*pow(den,-1,p)%p
def mob_eq(x,y,p):
    if x==INF and y==INF: return [0,0,1,0]
    if x==INF: return [1,0,-y%p,0]
    if y==INF: return [0,0,x%p,1]
    return [x%p,1,(-y*x)%p,(-y)%p]
if __name__=='__main__':
    sols={}
    for sub in itertools.combinations(range(len(probes)),3):
        M=nullspace_3x4([mob_eq(probes[i][0],probes[i][1],p) for i in sub],p)
        if M is None: continue
        a,b,cc,dd=M
        if (a*dd-b*cc)%p==0: continue
        good=sum(1 for x,y in probes if apply_mob(M,x,p)==y)
        if good==32:
            key=tuple(M); sols[key]=good
    print('solutions',len(sols))
    if sols:
        M=list(next(iter(sols)))
        print('M',M)
        a,b,cc,dd=M
        Minv=[dd,(-b)%p,(-cc)%p,a]
        # forward and inverse on target
        for label,MM in [('fwd',M),('inv',Minv)]:
            vals=[apply_mob(MM,t,p) for t in target]
            print(label,'vals',vals)
            if all(0<=v<256 for v in vals):
                bs=bytes(v for v in vals if v!=INF)
                print(label,'bytes',bs)
                print(label,'sha',hashlib.sha256(bs).hexdigest()==want)
                if hashlib.sha256(bs).hexdigest()==want:
                    open('scratch/archive/rec14_1_answer.txt','wb').write(bs)
