import json
rec=json.load(open('scratch/ch32/page30.json'))
o=rec['observations']; p=o['p']; rows=o['rows']; x0=rows[0][0]; rel=o['first_relabel']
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
F=interp([(xs[i],y2[i]) for i in range(4)],p)
G=interp([(xs[i],y3[i]) for i in range(4)],p)
print('F',F,'matches',sum(ev(F,x,p)==y%p for x,y in zip(xs,y2)))
print('G',G,'matches',sum(ev(G,x,p)==y%p for x,y in zip(xs,y3)))
sols=[]
for a in range(p):
    b=(rel-a*x0)%p
    # verify all rows: F(a x + b) == y3 and G(x)==F(a x+b)
    if all(ev(F,(a*x+b)%p,p)==y%p for x,y in zip(xs,y3)):
        sols.append((a,b))
print('sols',sols)
if sols:
    a,b=sols[0]
    out=[a,b,F]
    open('scratch/ch32/result30.txt','w').write(json.dumps(out,separators=(',',':')))
