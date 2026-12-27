import json, random, itertools
from fractions import Fraction
d=json.load(open('scratch/archive/folio16.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
n=o['features']; bound=o['bound']; rows=o['rows']; badn=o['corrupt_rows']
print('features',n,'bound',bound,'rows',len(rows),'corrupt',badn)
def solve_frac(A,b):
    N=len(A); M=[[Fraction(A[i][j]) for j in range(N)]+[Fraction(b[i])] for i in range(N)]
    for col in range(N):
        pv=next((i for i in range(col,N) if M[i][col]!=0),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        p=M[col][col]; M[col]=[v/p for v in M[col]]
        for i in range(N):
            if i!=col and M[i][col]!=0:
                f=M[i][col]; M[i]=[M[i][j]-f*M[col][j] for j in range(N+1)]
    return [M[i][N] for i in range(N)]
random.seed(0)
sols=[]
for p in range(n):
    for q in range(p+1,n):
        get_sol=False
        for trial in range(5000):
            sub=random.sample(range(len(rows)),8)
            A=[]; bb=[]
            for i in sub:
                x=rows[i]['features']; y=rows[i]['output']
                A.append([1]+x+[x[p]*x[q]])
                bb.append(y)
            sol=solve_frac(A,bb)
            if sol is None: continue
            if any(v.denominator!=1 for v in sol): continue
            co=[int(v) for v in sol]
            if any(abs(v)>bound for v in co): continue
            if co[-1]==0: continue
            good=[]; bad=[]
            for idx,r in enumerate(rows):
                x=r['features']; pred=co[0]+sum(co[1+j]*x[j] for j in range(n))+co[7]*x[p]*x[q]
                if pred==r['output']: good.append(idx)
                else: bad.append(idx)
            if len(good)==len(rows)-badn:
                sols.append(((p,q),co,good,bad)); get_sol=True; break
        if get_sol: pass
print('solutions found',len(sols))
for s in sols:
    print('pair',s[0],'coef',s[1],'bad ids',[rows[i]['id'] for i in s[3]])
if sols:
    (p,q),co,good,bad=sols[0]
    # check unique
    badids=sorted(rows[i]['id'] for i in bad)
    coefstr=','.join(map(str,co))  # intercept, 6 linear, interaction
    ans=f"{p},{q}|{coefstr}|"+','.join(badids)
    print('ANSWER',ans)
    open('scratch/archive/rec16_1_answer.txt','w').write(ans)
