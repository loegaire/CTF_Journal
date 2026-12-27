import json, random, hashlib, base64
d=json.load(open('scratch/ch43/folio03.json'))
def binary_lattice(o):
    w=o['width']; traces=o['traces']; capture=o['capture']; maxf=o['max_faults_per_output_bit']; want=o.get('answer_sha256')
    xs=[t[0] for t in traces]; ys=[t[1] for t in traces]
    def solve_gf2(rows,rhs,nunk):
        basis={}; aug=[rows[i]|(rhs[i]<<nunk) for i in range(len(rows))]
        for r in aug:
            x=r
            while x & ((1<<nunk)-1):
                pv=(x&((1<<nunk)-1)).bit_length()-1
                if pv in basis: x^=basis[pv]
                else: basis[pv]=x; break
            else:
                if (x>>nunk)&1: return None
        if len(basis)<nunk: return None
        sol=0
        for pv in sorted(basis):
            row=basis[pv]; par=((row&((1<<pv)-1))&sol).bit_count()&1
            if ((row>>nunk)&1)^par: sol|=1<<pv
        return sol
    random.seed(0); masks=[]; consts=[]
    for j in range(w):
        ybit=[(y>>j)&1 for y in ys]; found=None
        for trial in range(20000):
            sub=random.sample(range(len(traces)),w+1)
            sol=solve_gf2([xs[i]|(1<<w) for i in sub],[ybit[i] for i in sub],w+1)
            if sol is None: continue
            mask=sol&((1<<w)-1); con=(sol>>w)&1
            good=sum(1 for x,y in traces if (((mask&x).bit_count()&1)^con)==((y>>j)&1))
            if good>=len(traces)-maxf: masks.append(mask); consts.append(con); found=True; break
        if not found: raise ValueError(f'bit {j} fail')
    def solve_sys(rows,rhs,n):
        M=[rows[i]|(rhs[i]<<n) for i in range(n)]
        for col in range(n):
            pv=next((i for i in range(col,n) if (M[i]>>col)&1),None)
            if pv is None: return None
            M[col],M[pv]=M[pv],M[col]
            for i in range(n):
                if i!=col and ((M[i]>>col)&1): M[i]^=M[col]
        return [((M[i]>>n)&1) for i in range(n)]
    def inv_apply(y):
        b=[((y>>j)&1)^consts[j] for j in range(w)]
        xb=solve_sys(masks,b,w)
        val=0
        for i,bit in enumerate(xb):
            if bit: val|=1<<i
        return val
    outs=[inv_apply(y) for y in capture]
    digits=(w+3)//4
    ans=','.join(f'{v:0{digits}x}' for v in outs)
    return ans
def affine_transport(obs):
    card=obs['card.json']; cb=obs['capture.bin.json'] if 'capture.bin.json' in obs else None
    # find obs with base64
    b64=None
    for name,val in obs.items():
        if isinstance(val,dict) and 'base64' in val: b64=val['base64']
    # our obs dict building may handle differently; adjust outside
    cal=card['calibration']; faults=card['faults']; init=card['initial_feedback']
    best=(0,None)
    for a in range(1,256,2):
        for x,y in cal:
            b=(y-a*x)%256
            good=sum(1 for x2,y2 in cal if (a*x2+b)%256==y2%256)
            if good>best[0]: best=(good,(a,b))
    print('affine cal best',best,'of',len(cal))
    a,b=best[1]
    # find base64
    ct=base64.b64decode(b64)
    print('capture len',len(ct),'size field',card['size'])
    y=ct
    ainv=pow(a,-1,256)
    x=bytearray()
    prev=init
    for yi in y:
        inp=(yi-b)*ainv%256
        xi=inp^prev
        x.append(xi)
        prev=yi
    print('reconstruct len',len(x),'sha',hashlib.sha256(bytes(x)).hexdigest(),'expected',card['archive_sha256'])
    print('offset256',bytes(x[256:256+48]))
    return bytes(x[256:256+48]).decode('latin1')
# build obs dicts
for c in d['cryptograms']:
    name=c['record']
    if name=='Binary Lattice':
        o=c['observations'][0]['json']
        ans=binary_lattice(o)
    elif name=='Affine Transport':
        obs={}
        for ob in c['observations']:
            if 'json' in ob: obs[ob['name']]=ob['json']
            if 'base64' in ob: obs[ob['name']+'.b64']={'base64':ob['base64']}
        ans=affine_transport(obs)
    else: raise ValueError(name)
    print(name,'->',ans)
