import json, random
rec=json.load(open('scratch/ch32/page32.json'))
o=rec['observations']; p=o['p']; rows=o['rows']
xs=[r[0] for r in rows]; ys=[r[1] for r in rows]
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
def ev(c,x,p):
    v=0
    for a in reversed(c): v=(v*x+a)%p
    return v
random.seed(0)
for trial in range(20000):
    sub=random.sample(range(len(rows)),8)
    F=interp([(xs[i],ys[i]) for i in sub],p)
    if F is None: continue
    good=[i for i in range(len(rows)) if ev(F,xs[i],p)==ys[i]%p]
    if len(good)==18:
        bad=[i for i in range(len(rows)) if i not in good]
        print('trial',trial,'F',F,'bad',bad)
        open('scratch/ch32/result32.txt','w').write(json.dumps([F,bad],separators=(',',':')))
        break
else: print('not found')
