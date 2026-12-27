import json, random
rec=json.load(open('scratch/ch32/page03.json'))
p=rec['observations']['p']; samples=rec['observations']['samples']
p=65537
xs=[s[0] for s in samples]; ys=[s[1] for s in samples]
n=len(samples)

def poly_interp(xs,ys,p):
    k=len(xs)
    # Newton divided differences
    coef=ys[:]
    for j in range(1,k):
        for i in range(k-1,j-1,-1):
            coef[i]= (coef[i]-coef[i-1])*pow((xs[i]-xs[i-j])%p,-1,p)%p
    # convert to standard basis
    res=[0]*k
    basis=[1]
    for i in range(k):
        for j,c in enumerate(basis): res[j]=(res[j]+coef[i]*c)%p
        nb=[0]*(len(basis)+1)
        for j,c in enumerate(basis):
            nb[j]=(nb[j]-c*xs[i])%p
            nb[j+1]=(nb[j+1]+c)%p
        basis=nb
    while len(res)>1 and res[-1]==0: res.pop()
    return res

def poly_eval(coef,x,p):
    v=0
    for c in reversed(coef): v=(v*x+c)%p
    return v

def try_decompose(F):
    # F deg 15; h=x^3 + a x^2 + b x (c0=0), g deg5
    # trim to length 16
    if len(F)!=16: return None
    g5=F[15]
    if g5==0: return None
    a=F[14]*pow((5*g5)%p,-1,p)%p
    # coeff x^13: g5*(10 a^2 + 5 b) + g4*? wait h^4 has max deg 12, so no g4 contribution at x13
    b=(F[13]*pow(g5,-1,p) - 10*a*a)%p*pow(5,-1,p)%p
    h=[0,b%p,a%p,1]
    # Build h^k and solve g from F = sum g_k h^k. We can determine g by top-down matching
    # powers h^k coefficients
    powers=[[1]]
    for k in range(1,6):
        prev=powers[-1]
        nxt=[0]*(len(prev)+3)
        for i,c in enumerate(prev):
            for j,hc in enumerate(h):
                nxt[i+j]=(nxt[i+j]+c*hc)%p
        powers.append(nxt)
    # g_k can be solved from highest degrees: degree 3k coefficient
    g=[0]*6
    rem=F[:]  # subtract g_k h^k from top degree down
    for k in range(5,-1,-1):
        deg=3*k
        gk=rem[deg]*pow(powers[k][deg],-1,p)%p
        g[k]=gk
        for j,c in enumerate(powers[k]):
            rem[j]=(rem[j]-gk*c)%p
    if any(c%p for c in rem): return None
    return h,g

random.seed(1)
found=None
for trial in range(2000):
    idx=random.sample(range(n),16)
    try:
        F=poly_interp([xs[i] for i in idx],[ys[i] for i in idx],p)
    except ZeroDivisionError:
        continue
    if len(F)!=16: continue
    res=try_decompose(F)
    if res is None: continue
    h,g=res
    # verify
    good=sum(1 for x,y in samples if poly_eval(g, poly_eval(h,x,p), p)==y)
    if good>=38:
        # count exact equality and which false
        bad=[i for i,(x,y) in enumerate(samples) if poly_eval(g,poly_eval(h,x,p),p)!=y]
        print('trial',trial,'good',good,'bad',bad)
        print('h',h,'g',g)
        out=h+g
        print('RESULT',out)
        open('scratch/ch32/result03.txt','w').write(json.dumps(out,separators=(',',':')))
        found=True; break
print('done',found)
