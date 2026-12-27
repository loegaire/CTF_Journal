import os, collections, struct, zlib
base='/home/thinh/ctf/bypassctf/scratch/21'
card=__import__('json').load(open(base+'/seq13_rack-card.json'))
p=card['field']; deg=card['degree']; cols=card['value_columns']
print("p",p,"deg",deg,"cols",cols)
files=sorted(f for f in os.listdir(base) if f.startswith('seq13_shards_'))
shards=[]
for fn in files:
    b=open(os.path.join(base,fn),'rb').read()
    tag=b[:10].decode(); x=b[10]; vals=list(struct.unpack('>20H', b[11:51]))
    sid=fn[len('seq13_shards_'):-4]
    shards.append(dict(sid=sid,tag=tag,x=x,vals=vals))
g=collections.defaultdict(list)
for s in shards: g[s['tag']].append(s)

def solve_mod(A,b,p):
    n=len(A); m=len(A[0])
    M=[[v%p for v in row]+[bv%p] for row,bv in zip(A,b)]
    r=0; piv=[]
    for col in range(m):
        sel=None
        for i in range(r,n):
            if M[i][col]: sel=i; break
        if sel is None: continue
        M[r],M[sel]=M[sel],M[r]
        inv=pow(M[r][col],-1,p)
        M[r]=[v*inv%p for v in M[r]]
        for i in range(n):
            if i!=r and M[i][col]:
                f=M[i][col]
                M[i]=[(M[i][j]-f*M[r][j])%p for j in range(m+1)]
        piv.append(col); r+=1
    for i in range(r,n):
        if M[i][m]: return None
    x=[0]*m
    for i,col in enumerate(piv): x[col]=M[i][m]
    return x

def bw(xs,ys,k,e,p):
    # P deg < k, up to e errors; Q deg < k+e, E monic degree e
    n=len(xs); unk=k+2*e
    A=[]; b=[]
    for xi,yi in zip(xs,ys):
        row=[]; xp=1
        for _ in range(k+e): row.append(xp); xp=xp*xi%p
        xp=1
        for _ in range(e): row.append((-yi*xp)%p); xp=xp*xi%p
        A.append(row); b.append(yi*pow(xi,e,p)%p)
    sol=solve_mod(A,b,p)
    if sol is None: return None
    Q=sol[:k+e]; E=sol[k+e:]+[1]
    # divide Q by E
    R=Q[:]; qlen=k
    P=[0]*qlen
    for i in range(qlen-1,-1,-1):
        c=R[i+e]*pow(E[-1],-1,p)%p  # E monic so divide by 1
        P[i]=c
        for j in range(e+1): R[i+j]=(R[i+j]-c*E[j])%p
    return P,E

def peval(coef,x,p):
    r=0
    for c in reversed(coef): r=(r*x+c)%p
    return r

group_polys={}
bad_shards=set()
for tag in sorted(g):
    grp=g[tag]; xs=[s['x'] for s in grp]
    polys=[]
    errsets=[]
    for c in range(cols):
        ys=[s['vals'][c] for s in grp]
        res=bw(xs,ys,deg+1,2,p)
        assert res is not None,(tag,c)
        P,E=res
        # verify
        errs=[i for i in range(len(xs)) if peval(P,xs[i],p)!=ys[i]]
        assert len(errs)<=2,(tag,c,errs)
        polys.append(P); errsets.append(tuple(errs))
    common=set(errsets[0])
    print("tag",tag,"errsets per col:",collections.Counter(errsets))
    # corrupt shards = indices err in most/all columns
    cnt=collections.Counter()
    for es in errsets:
        for i in es: cnt[i]+=1
    print("  err counts:",cnt)
    for i,cc in cnt.items():
        if cc>=cols//2:
            bad_shards.add(grp[i]['sid'])
    group_polys[tag]=polys
    # coefficients: 8 rows x 20 cols, constant first
    rowbytes=[]
    for d in range(deg+1):
        row=[polys[c][d] for c in range(cols)]
        print("   deg",d,"row max",max(row),"has256",256 in row)
        rowbytes.append(row)
print("total bad shards",len(bad_shards),sorted(bad_shards))
