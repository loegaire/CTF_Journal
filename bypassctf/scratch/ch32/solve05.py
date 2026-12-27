import json
rec=json.load(open('scratch/ch32/page05.json'))
p=rec['observations']['p']; ps=rec['observations']['traces']  # ps[k-1]=p_k
n=12
e=[0]*(n+1); e[0]=1
for k in range(1,n+1):
    s=0
    for i in range(1,k+1):
        term=e[k-i]*ps[i-1]
        s += term if i%2==1 else -term
    e[k]=(s%p)*pow(k,-1,p)%p
print('e',e)
# polynomial coefficients descending: x^n - e1 x^{n-1} + e2 ...
poly=[((-1)**j * e[j])%p for j in range(n+1)]
def ev(coef,x,p):
    v=0
    for c in coef: v=(v*x+c)%p
    return v
roots=[x for x in range(1,20000) if ev(poly,x,p)==0]
print('roots',len(roots),roots)
# verify power sums
ok=all(sum(pow(r,k,p) for r in roots)%p==ps[k-1]%p for k in range(1,n+1))
print('verify',ok)
if len(roots)==12 and ok:
    roots.sort()
    open('scratch/ch32/result05.txt','w').write(json.dumps(roots,separators=(',',':')))
    print('saved',roots)
