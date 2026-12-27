import json, random
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq11_fractional.json'))
p=d['prime']; nd=d['numerator_degree']; dd=d['denominator_degree']; faults=d['faults']; rows=d['rows']
print("p",p,"numdeg",nd,"dendeg",dd,"faults",faults,"rows",len(rows))
def row_for(x,y):
    # unknowns: n0..n5, d0..d3
    xp=[1]
    for _ in range(nd): xp.append(xp[-1]*x%p)
    row=[xp[j] for j in range(nd+1)] + [(-y*xp[j])%p for j in range(dd)]
    rhs=y*xp[dd]%p  # y * x^dd
    return row,rhs
def solve_mod(A,b,p):
    n=len(A); m=len(A[0])
    M=[[v%p for v in row]+[bv%p] for row,bv in zip(A,b)]
    r=0; piv=[]
    for col in range(m):
        sel=None
        for i in range(r,n):
            if M[i][col]: sel=i; break
        if sel is None: continue
        M[r],M[sel]=M[sel],M[r]
        inv=pow(M[r][col],-1,p)
        M[r]=[v*inv%p for v in M[r]]
        for i in range(n):
            if i!=r and M[i][col]:
                f=M[i][col]
                M[i]=[(M[i][j]-f*M[r][j])%p for j in range(m+1)]
        piv.append(col); r+=1
    if r<n: return None
    return [M[i][m]%p for i in range(n)]
eqs=[row_for(x,y) for x,y in rows]
def verify(sol):
    n=sol[:nd+1]; dc=sol[nd+1:]
    # numerator deg exact
    if n[-1]%p==0: return None
    ok=0; bad=[]
    for idx,(x,y) in enumerate(rows):
        N=sum(n[j]*pow(x,j,p) for j in range(nd+1))%p
        D=(pow(x,dd,p)+sum(dc[j]*pow(x,j,p) for j in range(dd)))%p
        if D==0: return None
        if N*pow(D,-1,p)%p==y%p: ok+=1
        else: bad.append(idx)
    return ok,bad,n,dc
random.seed(1)
best=None
for t in range(3000):
    idx=random.sample(range(len(rows)),10)
    A=[eqs[i][0] for i in idx]; b=[eqs[i][1] for i in idx]
    sol=solve_mod(A,b,p)
    if sol is None: continue
    res=verify(sol)
    if res and res[0]>=(len(rows)-faults-1):
        if best is None or res[0]>best[0]:
            best=(res[0],res[1],res[2],res[3])
            print("trial",t,"matches",res[0],"bad",res[1])
        if best[0]==len(rows)-faults: break
print("BEST matches",best[0],"expected",len(rows)-faults)
ok,bad,n,dc=best
print("numerator const-first",n)
print("denominator const-first (incl monic 1)",dc+[1])
badx=sorted(rows[i][0] for i in bad)
print("bad x sorted",badx)
ans=','.join(map(str,n))+'|'+','.join(map(str,dc+[1]))+'|'+','.join(map(str,badx))
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq11_refraction_answer.txt','w').write(ans)
