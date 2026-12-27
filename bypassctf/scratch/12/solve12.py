import sys, json, random, itertools, hashlib, hmac
sys.path.insert(0,'/home/thinh/.local/lib/python3.14/site-packages')
from fpylll import IntegerMatrix, LLL, BKZ

P = 2147483647  # TAG_FIELD

def cr(a,b,c,d):
    num = (a-c)*(b-d) % P
    den = (a-d)*(b-c) % P
    if den == 0: return None
    return num * pow(den, -1, P) % P

def canon(vals):
    a,b,c,d = vals
    r = cr(a,b,c,d)
    if r is None: return None
    cand=[r]
    if r%P: cand.append(pow(r,-1,P))
    if (1-r)%P:
        cand.append(1-r); cand.append(pow((1-r)%P,-1,P))
        cand.append((r-1)*pow(r,-1,P)%P if r%P else None)
        cand.append(r*pow((r-1)%P,-1,P)%P)
    cand=[x for x in cand if x is not None]
    return min(cand)

def mobius_from_3(pairs):
    rows=[[x%P,1,(-y*x)%P,(-y)%P] for x,y in pairs]
    r0,r1,r2=rows
    def det3(m):
        return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
               -m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
               +m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0])) % P
    v=[det3([[r0[1],r0[2],r0[3]],[r1[1],r1[2],r1[3]],[r2[1],r2[2],r2[3]]]),
       -det3([[r0[0],r0[2],r0[3]],[r1[0],r1[2],r1[3]],[r2[0],r2[2],r2[3]]]),
       det3([[r0[0],r0[1],r0[2]],[r1[0],r1[1],r1[3]],[r2[0],r2[1],r2[3]]]) if False else det3([[r0[0],r0[1],r0[3]],[r1[0],r1[1],r1[3]],[r2[0],r2[1],r2[3]]]),
       -det3([[r0[0],r0[1],r0[2]],[r1[0],r1[1],r1[2]],[r2[0],r2[1],r2[2]]])]
    v=[t%P for t in v]
    if all(t==0 for t in v): return None
    return tuple(v)

def apply_mob(M,x):
    a,b,c,d=M
    den=(c*x+d)%P
    if den==0: return None
    return (a*x+b)%P * pow(den,-1,P)%P

def find_map(S0,S1,trials=6000,seed=1):
    rng=random.Random(seed)
    S0=list(S0); S1=list(S1); set1=set(S1)
    m1={}
    c=0
    while c<trials:
        t=tuple(rng.sample(S1,4)); cc=canon(t)
        if cc is not None:
            m1.setdefault(cc,t); c+=1
    best=None
    for _ in range(trials):
        t0=tuple(rng.sample(S0,4)); cc=canon(t0)
        if cc is None or cc not in m1: continue
        t1=m1[cc]
        for perm in itertools.permutations(t1):
            pairs=list(zip(t0,perm))
            M=mobius_from_3(pairs[:3])
            if M is None: continue
            if apply_mob(M,pairs[3][0])!=pairs[3][1]: continue
            hits=sum(1 for x in S0 if apply_mob(M,x) in set1)
            if best is None or hits>best[0]:
                best=(hits,M)
            if best[0]==64: return best
    return best

def main():
    d=json.load(open('/home/thinh/ctf/bypassctf/scratch/12/extracted/quarantine_receipts.json'))
    disps=d['dispatchers']
    T=[dec['tickets'] for dec in disps]
    S=[set(t) for t in T]
    match={}
    for (i,j) in [(0,1),(0,2),(1,2)]:
        hits,M=find_map(S[i],S[j])
        print("map",i,j,"hits",hits)
        assert hits==64, (i,j,hits)
        match[(i,j)]=M
    # consistency: g12(g01(x)) == g02(x) for shared
    g01=match[(0,1)]; g02=match[(0,2)]; g12=match[(1,2)]
    idx=[{a:p for p,a in enumerate(T[i])} for i in range(3)]
    shared0=[]; shared0_to1={}; shared0_to2={}
    for p,a0 in enumerate(T[0]):
        a1=apply_mob(g01,a0); a2=apply_mob(g02,a0)
        if a1 in S[1] and a2 in S[2]:
            q1=idx[1][a1]; q2=idx[2][a2]
            assert apply_mob(g12,a1)==a2
            shared0.append(p); shared0_to1[p]=q1; shared0_to2[p]=q2
    print("shared field0 positions:",len(shared0))
    assert len(shared0)==64
    # Also verify shared sets sizes in fields 1,2
    print("field1 shared count:", sum(1 for a1 in T[1] if apply_mob(g12,a1) in S[2]))
    # Build latent assignment: core ids 0..63, then locals per field
    assign=[[None]*72 for _ in range(3)]
    core_pos0=shared0
    for c,p in enumerate(core_pos0):
        assign[0][p]=c
        assign[1][shared0_to1[p]]=c
        assign[2][shared0_to2[p]]=c
    nxt=64
    for i in range(3):
        for p in range(72):
            if assign[i][p] is None:
                assign[i][p]=nxt; nxt+=1
    n_latent=nxt
    print("n_latent",n_latent)
    assert n_latent==88
    N=2*n_latent
    assert N==176

    # alpha,beta,gamma per field
    ABG={0:(1,256,0), 1:(256,1,0), 2:(1,-256,65280)}
    Arows=[]; qs=[]; consts=[]; meta=[]
    for i,dec in enumerate(disps):
        q=dec['field']; alpha,beta,gamma=ABG[i]
        coeffs_all=dec['receipts']
        for (cut,salt,coefs,vk) in coeffs_all:
            row=[0]*N
            s=0
            for p,cf in enumerate(coefs):
                lid=assign[i][p]
                row[2*lid]+=alpha*cf
                row[2*lid+1]+=beta*cf
                s+=cf
            const=gamma*s
            row=[v%q for v in row]
            # c_int = 128*sum(row) + salt + const - vk*2^cut   (using reduced row)
            c_int=128*sum(row)+salt+const-vk*(1<<cut)
            h=1<<(cut-1)
            d0=(-c_int+h)%q
            Arows.append(row); qs.append(q); consts.append(d0)
            meta.append((i,cut,salt,coefs,vk))
    m=len(Arows); print("m equations",m,"N",N)
    assert m==78

    # sanity: verify recurrence relation holds for any x via exact check? skip

    # Build lattice
    W=2048
    M=N+m
    rows=M+1
    B=IntegerMatrix(rows, rows)
    # columns: 0..N-1 latent, N..N+m-1 residue, last embedding
    for j in range(N):
        B[j, j]=W
        for k in range(m):
            B[j, N+k]=Arows[k][j]
    for k in range(m):
        B[N+k, N+k]=qs[k]
    for k in range(m):
        B[M, N+k]=consts[k]  # target d
    B[M, M]=1
    print("LLL start, dim",rows)
    LLL.reduction(B)
    print("LLL done")

    def verify_x(x):
        for i,dec in enumerate(disps):
            q=dec['field']; alpha,beta,gamma=ABG[i]
            for (cut,salt,coefs,vk) in dec['receipts']:
                tot=salt
                for p,cf in enumerate(coefs):
                    lid=assign[i][p]
                    u=x[2*lid]; v=x[2*lid+1]
                    tot+=cf*(alpha*u+beta*v+gamma)
                if (tot%q)>>cut != vk: return False
        return True

    found=None
    for r in range(rows):
        last=B[r, M]
        if last==0: continue
        if abs(last)!=1: continue
        ys=[B[r,j] for j in range(N)]
        if any(v%W for v in ys): continue
        y=[v//W for v in ys]
        for sign in (1,-1):
            x=[sign*v+128 for v in y]
            if all(0<=v<=255 for v in x):
                if verify_x(x):
                    found=x; print("FOUND via row",r,"sign",sign); break
        if found: break
    if not found:
        print("not found in ±1 rows; listing small last entries")
        for r in range(rows):
            last=B[r,M]
            if last!=0 and abs(last)<=5:
                print(r, last, [B[r,j] for j in range(min(5,N))])
        return
    x=found
    json.dump(x, open('/home/thinh/ctf/bypassctf/scratch/12/x_bytes.json','w'))
    # Build key: core positions sorted by alias ascending in field0
    core_sorted=sorted(core_pos0, key=lambda p: T[0][p])
    ledger=b''
    for p in core_sorted:
        lid=assign[0][p]
        ledger+=bytes([x[2*lid], x[2*lid+1]])
    key=hashlib.sha256(b"SALT-LAKE/QUARANTINE\x00"+ledger).digest()
    print("key",key.hex())
    tr=d['transmission']
    nonce=bytes.fromhex(tr['nonce']); ct=bytes.fromhex(tr['dispatch']); seal=bytes.fromhex(tr['seal'])
    calc_tag=hmac.digest(key, b"receipt\x00"+ct+nonce, "sha256")
    print("hmac match:", calc_tag==seal)
    if calc_tag==seal:
        stream=hashlib.shake_256(b"dispatch\x00"+key+nonce).digest(len(ct))
        flag=bytes(a^b for a,b in zip(ct,stream))
        print("FLAG:",flag)
        open('/home/thinh/ctf/bypassctf/scratch/12/flag.txt','wb').write(flag)

if __name__=="__main__":
    main()
