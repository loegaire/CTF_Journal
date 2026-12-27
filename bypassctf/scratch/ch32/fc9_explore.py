import json
d=json.load(open('artifacts/extracted/32_Salt_Lake_Cipher_solved.json'))
bench=d['bench']
p=65537
print('bench relation p65537:',all((a*b+c)%p==r for a,b,c,r in bench))
for a,b,c,r in bench[:5]: print(a,b,c,r,'calc',(a*b+c)%p)
for si,s in enumerate(d['streams']):
    cal=s['calibration']; sam=s['samples']
    print('='*40,'stream',si)
    print('cal x',sorted(set(r[0] for r in cal))[:20])
    print('cal tag',[r[1] for r in cal])
    print('cal y',[r[2] for r in cal])
    print('cal export',[r[3] for r in cal])
    print('sample tags set size',len(set(r[0] for r in sam)),'of',len(sam))
    calsetx=set(r[0] for r in cal); calstagt=set(r[1] for r in cal)
    samtag=set(r[0] for r in sam)
    print('sample tag overlap with cal x',len(calsetx&samtag),'with cal tag',len(calstagt&samtag))
    # any cal relation?
    for name,fn in [
        ('x*y',lambda x,t,y,e:(x*y)%p),
        ('t*y',lambda x,t,y,e:(t*y)%p),
        ('x*t',lambda x,t,y,e:(x*t)%p),
        ('x+y',lambda x,t,y,e:(x+y)%p),
        ('t+y',lambda x,t,y,e:(t+y)%p),
        ('x^2',lambda x,t,y,e:x*x%p),
    ]:
        print(name, sum(fn(*r)==r[3] for r in cal),'/',len(cal))
    # check if tag or y is poly of x with low degree by interpolation through first d+1 and test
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
    xs=[r[0] for r in cal]
    for col,name in [(1,'tag'),(2,'y'),(3,'export')]:
        ys=[r[col] for r in cal]
        # find minimal degree interpolating all 13: try d+1 subset = first d+1
        degs=[]
        for deg in range(0,13):
            c=interp(list(zip(xs[:deg+1],ys[:deg+1])),p)
            if c is not None and all(ev(c,x,p)==y%p for x,y in zip(xs,ys)):
                degs.append(deg); break
        print(name,'min poly degree in x:',degs)
