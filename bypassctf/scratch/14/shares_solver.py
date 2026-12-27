import re, json, random, hashlib, itertools
html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_020.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
p=j['p']; shares=j['shares']; sha=j['answer_sha256']
def f1(x): return (x*x+17*x+9)%p
def f2(x): return (x*x*x+3*x)%p
xs={}
for a in range(1,101):
    xs.setdefault(f1(a),[]).append(a)
xvals=[]; ys=[]
for s in shares:
    cand=[x for x in range(1,101) if f1(x)==s[0] and f2(x)==s[1]]
    assert len(cand)==1, (s,cand)
    xvals.append(cand[0]); ys.append(s[2])
print("x unique?",len(set(xvals))==len(xvals), "n",len(xvals), "xrange",min(xvals),max(xvals))
# polynomial ops mod p, coeff low->high
def poly_mul(a,b):
    r=[0]*(len(a)+len(b)-1)
    for i,ai in enumerate(a):
        if ai:
            for j,bj in enumerate(b):
                r[i+j]=(r[i+j]+ai*bj)%p
    return r
def poly_eval(a,x):
    v=0
    for c in reversed(a): v=(v*x+c)%p
    return v
def interpolate(points):
    # Lagrange
    res=[0]*len(points)
    for i,(xi,yi) in enumerate(points):
        num=[1]; den=1
        for j,(xj,yj) in enumerate(points):
            if i==j: continue
            num=poly_mul(num,[(-xj)%p,1])
            den=den*(xi-xj)%p
        scale=yi*pow(den,-1,p)%p
        for k,c in enumerate(num): res[k]=(res[k]+scale*c)%p
    return res
def trim(a):
    while len(a)>1 and a[-1]==0: a=a[:-1]
    return a

rng=random.Random(12345)
sol=None
for it in range(2000):
    idx=rng.sample(range(len(xvals)),12)
    pts=[(xvals[i],ys[i]) for i in idx]
    f=interpolate(pts)
    matches=sum(1 for x,y in zip(xvals,ys) if poly_eval(f,x)==y)
    if matches>=31:
        sol=(f,matches,idx); break
print("RANSAC it",it,"matches",sol[1] if sol else None)
f=trim(sol[0]); print("deg",len(f)-1,"coeffs low->high",f)
# identify wrong
wrong=[i for i,(x,y) in enumerate(zip(xvals,ys)) if poly_eval(f,x)!=y]
print("wrong count",len(wrong),"idx",wrong)
# sha candidates
cands=[','.join(map(str,f)), ','.join(map(str,f))+'\n', ' '.join(map(str,f))]
for c in cands:
    print(hashlib.sha256(c.encode()).hexdigest()==sha, repr(c[:120]))
# also maybe answer wants f and altered? no canonical said coefficients comma-separated.
