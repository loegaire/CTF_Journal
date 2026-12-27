import json, random
rec=json.load(open('scratch/ch32/page25.json'))
o=rec['observations']; p=o['p']; rows=o['rows']
xs=[r[0] for r in rows]; cols=[[r[1] for r in rows],[r[2] for r in rows],[r[3] for r in rows]]
def interp(pts,p):
    n=len(pts); M=[[pow(x,k,p) for k in range(n)]+[y%p] for x,y in pts]
    for c in range(n):
        pv=next((i for i in range(c,n) if M[i][c]%p),None)
        if pv is None: return None
        M[c],M[pv]=M[pv],M[c]
        inv=pow(M[c][c],-1,p); M[c]=[(v*inv)%p for v in M[c]]
        for i in range(n):
            if i!=c and M[i][c]%p:
                f=M[i][c]; M[i]=[(M[i][j]-f*M[c][j])%p for j in range(n+1)]
    return [M[i][n] for i in range(n)]
def ev(coef,x,p):
    v=0
    for c in reversed(coef): v=(v*x+c)%p
    return v
random.seed(0)
S=[]; goodsets=[]
for ci,(deg,need) in enumerate([(3,4),(6,7),(9,10)]):
    vals=cols[ci]
    for trial in range(50000):
        sub=random.sample(range(len(rows)),need)
        coef=interp([(xs[i],vals[i]) for i in sub],p)
        if coef is None: continue
        good=[i for i in range(len(rows)) if ev(coef,xs[i],p)==vals[i]%p]
        if len(good)==15:
            print('col',ci,'deg',deg,'trial',trial,'coef',coef,'good',good)
            S.append(coef); goodsets.append(set(good)); break
    else:
        print('FAILED col',ci); raise SystemExit
print('common good', len(goodsets[0]&goodsets[1]&goodsets[2]))
# use sympy to factor cubic in T over GF(257)[x]
import sympy as sp
x,T=sp.symbols('x T')
def topoly(coef): return sum(sp.Integer(c)*x**k for k,c in enumerate(coef))
S1=topoly(S[0]); S2=topoly(S[1]); S3=topoly(S[2])
expr=T**3 - S1*T**2 + S2*T - S3
print('expr',sp.expand(expr))
fac=sp.factor_list(expr, modulus=p)
print('factor_list',fac)
# factor_list returns (content, [(factor, mult),...])
factors=[f for f,m in fac[1]]
print('num factors',len(factors),[sp.degree(f,T) for f in factors])
# extract polynomials in x from factors
polys=[]
for f in factors:
    fp=sp.Poly(f,T).as_expr()  # linear in T (monic)
    # factor is T - poly(x), so poly = T - f
    px=sp.Poly(sp.expand(T-f),T).coeff_monomial(1)
    px=sp.expand(T-f)
    # actually f = T - h(x), so h = T - f? f=T-h => h=T-f
    h=sp.Poly(sp.expand(T-f),T).coeff_monomial(1)
    h=sp.expand(h)
    coefs=[int(sp.Poly(h,x).coeff_monomial(x**k))%p for k in range(4)]
    polys.append(coefs)
print('polys',polys)
polys.sort(key=lambda c:c[0])
print('sorted',polys)
open('scratch/ch32/result25.txt','w').write(json.dumps(polys,separators=(',',':')))
