import json, itertools
bench=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_bench.json'))
mir=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq10_mirrors.json'))
par=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/mirrors_params.json'))
p=par['p']; gain=par['gain']; bias=par['bias']; invg=pow(gain,-1,p)
rows=mir['rows']; deg=mir['degree']; ncorr=mir['corrupted_pairs']
print("p",p,"gain",gain,"bias",bias,"rows",len(rows),"deg",deg,"corrupted",ncorr)
def poly_eval(coef,x,p):
    r=0
    for c in reversed(coef): r=(r*x+c)%p
    return r
def interp(xs,ys,p):
    n=len(xs); coef=[0]*n
    for i in range(n):
        b=[1]; den=1
        for j in range(n):
            if j==i: continue
            xj=xs[j]
            nb=[0]*(len(b)+1)
            for k,v in enumerate(b):
                nb[k]=(nb[k]-v*xj)%p; nb[k+1]=(nb[k+1]+v)%p
            b=nb; den=den*(xs[i]-xj)%p
        f=ys[i]*pow(den,-1,p)%p
        for k,v in enumerate(b): coef[k]=(coef[k]+v*f)%p
    return coef
def poly_trim(c):
    while len(c)>1 and c[-1]%p==0: c.pop()
    return c

def solve_linear(A,b,p):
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
    for i in range(r,n):
        if M[i][m]: return None
    x=[0]*m
    for i,col in enumerate(piv): x[col]=M[i][m]
    return x

def berlekamp_welch(xs,ys,k,e,p):
    # P degree < k, e errors max; Q degree < k+e, E monic degree e
    # unknowns: Q coeffs (k+e), E coeffs e (leading fixed 1)
    n=len(xs); nunk=k+2*e
    A=[]; b=[]
    for xi,yi in zip(xs,ys):
        row=[]
        xp=1
        for _ in range(k+e): row.append(xp); xp=xp*xi%p
        # -yi * (E coeffs x^0..x^{e-1})
        xp=1
        for _ in range(e): row.append((-yi*xp)%p); xp=xp*xi%p
        A.append(row)
        b.append((yi*pow(xi,e,p))%p)  # RHS = yi * x^e (since E monic deg e)
    sol=solve_linear(A,b,p)
    if sol is None: return None
    Q=sol[:k+e]; Ec=sol[k+e:]+[1]
    # divide Q by E
    Q=Q[:]; E=Ec[:]
    # polynomial division Q/E
    qlen=len(Q)-len(E)+1
    P=[0]*max(qlen,1)
    R=Q[:]
    for i in range(len(Q)-len(E),-1,-1):
        if len(R)<=i+len(E)-1: continue
        c=R[i+len(E)-1]*pow(E[-1],-1,p)%p
        P[i]=c
        for j in range(len(E)): R[i+j]=(R[i+j]-c*E[j])%p
    return poly_trim(P), poly_trim(E)

# compute x, S, R for rows
xs=[]; S=[]; R=[]
for r in rows:
    tag=r['tag']; y,z=r['pair']
    x=(tag-bias)*invg%p
    xs.append(x); S.append((y+z)%p); R.append(y*z%p)
# recover A degree<=8 (k=9), e=8 -> n=38 >= 9+16=25
resA=berlekamp_welch(xs,S,9,ncorr,p)
print("A recovered:",resA[0] if resA else None)
resB=berlekamp_welch(xs,R,17,ncorr,p)
print("B recovered:",resB[0] if resB else None)
A=resA[0]; B=resB[0]
# find good rows (both S and R match)
good=[i for i in range(len(rows)) if poly_eval(A,xs[i],p)==S[i] and poly_eval(B,xs[i],p)==R[i]]
bad=[i for i in range(len(rows)) if i not in good]
print("good",len(good),"bad",len(bad),"expected bad",ncorr)
print("bad row indices",bad)
# find P,Q via assignments on 9 good rows
g9=good[:9]
found=None
for mask in range(1<<9):
    px=[xs[g9[k]] for k in range(9)]
    py=[rows[g9[k]]['pair'][(mask>>k)&1] for k in range(9)]
    P=interp(px,py,p); P=poly_trim(P)
    if len(P)-1!=deg: continue
    Q=[(A[i] if i<len(A) else 0)-(P[i] if i<len(P) else 0) for i in range(max(len(A),len(P)))]
    Q=poly_trim([c%p for c in Q])
    if len(Q)-1!=deg: continue
    if P[-1]==Q[-1]: continue
    ok=True
    for i in good:
        pv=poly_eval(P,xs[i],p); qv=poly_eval(Q,xs[i],p)
        if sorted([pv,qv])!=sorted(rows[i]['pair']): ok=False; break
    if ok:
        # check P*Q == B
        prod=[0]*(len(P)+len(Q)-1)
        for i1,c1 in enumerate(P):
            for j1,c2 in enumerate(Q): prod[i1+j1]=(prod[i1+j1]+c1*c2)%p
        prod=poly_trim(prod)
        if prod==B:
            found=(P,Q); print("FOUND P,Q mask",mask); break
print("found:",found)
P,Q=found
print("P (const-first):",P)
print("Q (const-first):",Q)
bad_x=sorted(xs[i] for i in bad)
print("bad x sorted:",bad_x)
v1,v2=sorted([P,Q])
print("lex smaller vector:",v1 if v1<v2 else v2)
ans=f"{p},{gain},{bias}|"+','.join(map(str,v1))+ '|' + ','.join(map(str,v2)) + '|' + ','.join(map(str,bad_x))
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq10_mirrors_answer.txt','w').write(ans)
