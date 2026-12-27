import json, random
rec=json.load(open('scratch/ch32/page24.json'))
o=rec['observations']; p=o['p']; rows=o['rows']; anchor=o['B_anchor']
xs=[r[0] for r in rows]; c2=[r[1] for r in rows]; c3=[r[2] for r in rows]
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
A=interp(list(zip(xs[:8],c2[:8])),p)
assert all(ev(A,x,p)==y%p for x,y in zip(xs,c2))
print('A',A)
random.seed(0)
for trial in range(20000):
    sub=random.sample(range(len(rows)),8)
    C=interp([(xs[i],c3[i]) for i in sub],p)
    if C is None: continue
    good=[i for i,(x,z) in enumerate(zip(xs,c3)) if ev(C,x,p)==z%p]
    if len(good)==18:
        print('trial',trial,'C',C,'good',good)
        idx,val=anchor
        k=(C[idx]-val)*pow(A[idx],-1,p)%p
        B=[(C[j]-k*A[j])%p for j in range(8)]
        print('k',k,'B',B,'B[idx]',B[idx],'anchor',val)
        assert B[idx]==val%p
        out=[k]+A+B
        open('scratch/ch32/result24.txt','w').write(json.dumps(out,separators=(',',':')))
        break
else: print('not found')
