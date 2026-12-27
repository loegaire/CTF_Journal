import json, itertools
rec=json.load(open('scratch/ch32/page25.json'))
o=rec['observations']; p=o['p']; rows=o['rows']
xs=[r[0] for r in rows]; cols=[[r[1] for r in rows],[r[2] for r in rows],[r[3] for r in rows]]
good=[0,2,3,4,5,6,9,10,11,12,13,14,15,17,18]
# Recover S1,S2,S3 from good rows directly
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
S1=interp([(xs[i],cols[0][i]) for i in good[:4]],p)
S2=interp([(xs[i],cols[1][i]) for i in good[:7]],p)
S3=interp([(xs[i],cols[2][i]) for i in good[:10]],p)
print('S1',S1,'S2',S2,'S3',S3)
for i in good:
    x=xs[i]
    assert ev(S1,x,p)==cols[0][i] and ev(S2,x,p)==cols[1][i] and ev(S3,x,p)==cols[2][i]
def roots_at(x):
    e1,e2,e3=ev(S1,x,p),ev(S2,x,p),ev(S3,x,p)
    rs=[y for y in range(p) if (y*y%p*y - e1*y*y + e2*y - e3)%p==0]
    # include multiplicity by counting polynomial degree? cubic has 3 roots counted with mult; find multiplicities
    out=[]
    for y in rs:
        # multiplicity: evaluate derivative? just repeat if y repeated
        # count via polynomial division? simple: test f(y), f'(y)
        fv=(y**3 - e1*y*y + e2*y - e3)%p
        dfv=(3*y*y - 2*e1*y + e2)%p
        ddfv=(6*y - 2*e1)%p
        if dfv!=0: out.append(y)
        elif ddfv!=0: out.extend([y,y])
        else: out.extend([y,y,y])
    return out, (e1,e2,e3)
pts=[xs[i] for i in good[:4]]
rootsets=[]
for x in pts:
    rs,abc=roots_at(x)
    print('x',x,'roots',rs,'len',len(rs))
    rootsets.append(rs)
# enumerate permutations at each point; fix first point order sorted
base=sorted(rootsets[0])
sols=[]
for perms in itertools.product(list(set(itertools.permutations(range(3)))), repeat=3):
    mats=[base]+[[rootsets[j][perms[j-1][k]] for k in range(3)] for j in range(1,4)]
    polys=[]
    ok=True
    for k in range(3):
        c=interp([(pts[j],mats[j][k]%p) for j in range(4)],p)
        if c is None: ok=False; break
        polys.append(c)
    if not ok: continue
    # verify symmetric sums at all good points
    allok=True
    for i in good:
        x=xs[i]
        vals=[ev(c,x,p) for c in polys]
        # check e1,e2,e3
        e1=sum(vals)%p; e2=(vals[0]*vals[1]+vals[0]*vals[2]+vals[1]*vals[2])%p; e3=vals[0]*vals[1]%p*vals[2]%p
        if (e1,e2,e3)!=(cols[0][i]%p,cols[1][i]%p,cols[2][i]%p): allok=False; break
    if allok:
        polys.sort(key=lambda c:c[0])
        if polys not in sols: sols.append(polys)
print('solutions',len(sols))
for s in sols: print(s)
if sols:
    open('scratch/ch32/result25.txt','w').write(json.dumps(sols[0],separators=(',',':')))
