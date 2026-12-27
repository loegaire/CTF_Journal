import json, itertools, hashlib, random
from fractions import Fraction
d=json.load(open('scratch/ch43/folio01.json'))
def projective(o):
    p=o['p']; probes=o['probes']; target=o['target']; want=o.get('answer_sha256'); INF=p
    def nullspace_3x4(rows):
        M=[[v%p for v in r] for r in rows]; piv=[]; r=0
        for cc in range(4):
            pv=next((i for i in range(r,3) if M[i][cc]%p),None)
            if pv is None: continue
            M[r],M[pv]=M[pv],M[r]; inv=pow(M[r][cc],-1,p); M[r]=[(v*inv)%p for v in M[r]]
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
    def apply_mob(M,x):
        a,b,cc,dd=M
        if x==INF:
            return INF if cc%p==0 else a*pow(cc,-1,p)%p
        den=(cc*x+dd)%p
        return INF if den==0 else (a*x+b)%p*pow(den,-1,p)%p
    def eq(x,y):
        if x==INF and y==INF: return [0,0,1,0]
        if x==INF: return [1,0,-y%p,0]
        if y==INF: return [0,0,x%p,1]
        return [x%p,1,(-y*x)%p,(-y)%p]
    best=(0,None)
    for sub in itertools.combinations(range(len(probes)),3):
        M=nullspace_3x4([eq(probes[i][0],probes[i][1]) for i in sub])
        if M is None: continue
        a,b,cc,dd=M
        if (a*dd-b*cc)%p==0: continue
        good=sum(1 for x,y in probes if apply_mob(M,x)==y)
        if good>best[0]: best=(good,M)
    good,M=best; print('projective best good',good,'of',len(probes),'M',M)
    a,b,cc,dd=M; Minv=[dd,(-b)%p,(-cc)%p,a]
    for label,MM in [('inv',Minv),('fwd',M)]:
        vals=[apply_mob(MM,t) for t in target]
        if all(0<=v<256 for v in vals):
            try:
                bs=bytes(vals)
                if want and hashlib.sha256(bs).hexdigest()==want:
                    return bs.decode('latin1')
                if not want and all(32<=v<127 for v in vals):
                    return bs.decode('latin1')
            except Exception as e: pass
    raise ValueError('projective failed')
def interaction_ghost(o):
    n=o['features']; bound=o['bound']; rows=o['rows']; badn=o['corrupt_rows']
    def solve_frac(A,bb):
        N=len(A); M=[[Fraction(A[i][j]) for j in range(N)]+[Fraction(bb[i])] for i in range(N)]
        for col in range(N):
            pv=next((i for i in range(col,N) if M[i][col]!=0),None)
            if pv is None: return None
            M[col],M[pv]=M[pv],M[col]; pv0=M[col][col]; M[col]=[v/pv0 for v in M[col]]
            for i in range(N):
                if i!=col and M[i][col]!=0:
                    f=M[i][col]; M[i]=[M[i][j]-f*M[col][j] for j in range(N+1)]
        return [M[i][N] for i in range(N)]
    random.seed(0); sols=[]
    for p in range(n):
        for q in range(p+1,n):
            for trial in range(3000):
                sub=random.sample(range(len(rows)),8)
                A=[[1]+rows[i]['features']+[rows[i]['features'][p]*rows[i]['features'][q]] for i in sub]
                bb=[rows[i]['output'] for i in sub]
                sol=solve_frac(A,bb)
                if sol is None: continue
                if any(v.denominator!=1 for v in sol): continue
                co=[int(v) for v in sol]
                if any(abs(v)>bound for v in co): continue
                if co[-1]==0: continue
                bad=[]; good=0
                for idx,r in enumerate(rows):
                    x=r['features']; pred=co[0]+sum(co[1+j]*x[j] for j in range(n))+co[7]*x[p]*x[q]
                    if pred==r['output']: good+=1
                    else: bad.append(idx)
                if good==len(rows)-badn:
                    sols.append((p,q,co,bad)); break
    print('interaction sols',len(sols))
    if not sols: raise ValueError('interaction failed')
    p,q,co,bad=sols[0]
    badids=sorted(rows[i]['id'] for i in bad)
    return f"{p},{q}|"+','.join(map(str,co))+'|'+','.join(badids)
answers=[]
for c in d['cryptograms']:
    name=c['record']; o=c['observations'][0]['json']
    if name=='Projective Alphabet': a=projective(o)
    elif name=='Interaction Ghost': a=interaction_ghost(o)
    else: raise ValueError('unknown '+name)
    # verify sha if present anywhere in observations
    print(name,'->',a)
    answers.append(a)
print('PREV:',answers)
open('scratch/ch43/folio01_answers.json','w').write(json.dumps(answers))
