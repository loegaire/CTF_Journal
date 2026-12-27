import json
rec=json.load(open('scratch/ch32/page02.json'))
P=rec['observations']['P']; Q=rec['observations']['Q']; n=31
def solve(v):
    f=[None]*n; f[0]=v; inv={v:0}
    changed=True
    while changed:
        changed=False
        for Pi,Qi in zip(P,Q):
            for x in range(n):
                if f[x] is not None:
                    y=f[x]
                    # f[Pi[x]] = Qi[y]
                    a=Pi[x]; b=Qi[y]
                    if f[a] is None:
                        if b in inv: return None
                        f[a]=b; inv[b]=a; changed=True
                    elif f[a]!=b: return None
                if x in inv:
                    # inverse propagation: f[Pi^-1[x]] = Qi^-1[f[x]]
                    y=inv[x]; b=Qi.index(x); a=Pi.index(y)
                    if f[a] is None:
                        if b in inv: return None
                        f[a]=b; inv[b]=a; changed=True
                    elif f[a]!=b: return None
    if any(z is None for z in f): return None
    return f
sols=[]
for v in range(n):
    f=solve(v)
    if f is not None and sorted(f)==list(range(n)): sols.append(f)
print('solutions',len(sols))
for s in sols:
    # verify
    ok=all(all(Qi[s[x]]==s[Pi[x]] for x in range(n)) for Pi,Qi in zip(P,Q))
    print('ok',ok,s)
    if ok:
        open('scratch/ch32/result02.txt','w').write(json.dumps(s,separators=(',',':')))
