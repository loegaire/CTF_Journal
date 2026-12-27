import json
rec=json.load(open('scratch/ch32/page42.json'))
o=rec['observations']; p=o['p']; rows=o['rows']; anchors=o['anchors']; query=o['query']
xs=[r[0] for r in rows]; y2=[r[1] for r in rows]; y3=[r[2] for r in rows]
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
F=interp([(xs[i],y2[i]) for i in range(7)],p)
print('F',F,'matches col2',sum(ev(F,x,p)==y%p for x,y in zip(xs,y2)))
# anchors assume [[x0, tx0],[x1,tx1]]
(x0,t0),(x1,t1)=anchors
b=(t1-t0)*pow((x1-x0)%p,-1,p)%p
a=(t0-b*x0)%p
print('a,b',a,b)
ok=all(ev(F,(a+b*x)%p,p)==y%p for x,y in zip(xs,y3))
print('col3 verify',ok)
res=[ev(F,(a+b*q)%p,p) for q in query]
out=[a,b,res]
print('out',out)
if ok:
    open('scratch/ch32/result42.txt','w').write(json.dumps(out,separators=(',',':')))
