import json, random, itertools
from fractions import Fraction
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq15_samples.json'))
rows=d['rows']; nf=d['features']; bound=d['bound']; ncorr=d['corrupt_rows']; nrows=len(rows)
want=nrows-ncorr
print("nrows",nrows,"want",want,"bound",bound)
def make_row(feats,pair):
    p,q=pair
    return [1]+feats+[feats[p]*feats[q]]
def solve_frac(A,b):
    n=len(A); m=len(A[0])
    M=[[Fraction(x) for x in row]+[Fraction(bv)] for row,bv in zip(A,b)]
    r=0; piv=[]
    for col in range(m):
        sel=None
        for i in range(r,n):
            if M[i][col]!=0: sel=i; break
        if sel is None: continue
        M[r],M[sel]=M[sel],M[r]
        inv=M[r][col]
        M[r]=[v/inv for v in M[r]]
        for i in range(n):
            if i!=r and M[i][col]!=0:
                f=M[i][col]
                M[i]=[M[i][j]-f*M[r][j] for j in range(m+1)]
        piv.append(col); r+=1
    if r<n: return None
    return [M[i][n] for i in range(n)]
def predict(feats,pair,coef):
    p,q=pair
    return coef[0]+sum(coef[1+i]*feats[i] for i in range(nf))+coef[7]*feats[p]*feats[q]
random.seed(123)
solutions=[]
for pair in itertools.combinations(range(nf),2):
    A_all=[make_row(r['features'],pair) for r in rows]
    ys=[r['output'] for r in rows]
    tried=0
    for t in range(1500):
        idx=random.sample(range(nrows),8)
        sol=solve_frac([A_all[i] for i in idx],[ys[i] for i in idx])
        if sol is None: continue
        if not all(x.denominator==1 for x in sol): continue
        coef=[int(x) for x in sol]
        if not all(-bound<=c<=bound for c in coef): continue
        matches=sum(1 for i in range(nrows) if predict(rows[i]['features'],pair,coef)==ys[i])
        if matches>=want-1:
            bad=[rows[i]['id'] for i in range(nrows) if predict(rows[i]['features'],pair,coef)!=ys[i]]
            solutions.append((matches,pair,coef,bad))
            print("pair",pair,"matches",matches,"coef",coef,"bad",len(bad))
            break
print("solutions found:",len(solutions))
best=max(solutions,key=lambda s:s[0])
matches,pair,coef,bad=best
print("best matches",matches,"expected",want)
bad_sorted=sorted(bad)
print("bad ids",bad_sorted)
ans=f"{pair[0]},{pair[1]}|{coef[0]},"+','.join(map(str,coef[1:]))+'|'+','.join(bad_sorted)
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq15_interaction_answer.txt','w').write(ans)
