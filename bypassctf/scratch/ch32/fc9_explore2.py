import json, itertools
d=json.load(open('artifacts/extracted/32_Salt_Lake_Cipher_solved.json'))
p=65539
allvals=[]
for s in d['streams']:
    for r in s['calibration']: allvals+=r
    for r in s['samples']: allvals+=r
print('max val',max(allvals),'>=p?',sum(v>=p for v in allvals),'distinct vals>=65537',sorted(set(v for v in allvals if v>=65537))[:10])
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
# check simple formulas for calibration export in terms of x,tag,y
funcs={
 't*y':lambda x,t,y:t*y,
 't*y+x':lambda x,t,y:t*y+x,
 't*y+x*c':lambda x,t,y:t*y+x,
 'x*y':lambda x,t,y:x*y,
 'x*t':lambda x,t,y:x*t,
 'x*t+y':lambda x,t,y:x*t+y,
 '(x*t+y)':lambda x,t,y:x*t+y,
 'x+y+t':lambda x,t,y:x+y+t,
 't^2+y':lambda x,t,y:t*t+y,
 'x^2+y':lambda x,t,y:x*x+y,
 't*y^?':lambda x,t,y:t*y,
}
for si,s in enumerate(d['streams']):
    cal=s['calibration']
    print('='*30,'stream',si)
    for name,f in funcs.items():
        cnt=sum(f(x,t,y)%p==e%p for x,t,y,e in cal)
        if cnt: print(name,cnt)
    # test low-degree polynomial relations between x and each col, allowing 3 outliers
    xs=[r[0] for r in cal]
    for col,name in [(1,'tag'),(2,'y'),(3,'export')]:
        ys=[r[col] for r in cal]
        best=0; bestdeg=None
        for sub in itertools.combinations(range(13),10):
            c=interp([(xs[i],ys[i]) for i in sub],p)
            if c is None: continue
            good=sum(ev(c,x,p)==y%p for x,y in zip(xs,ys))
            if good>best: best=good; bestdeg=(sub,c)
            if best==13: break
        print(name,'best good',best,'of13, sub',bestdeg[0] if bestdeg else None)
