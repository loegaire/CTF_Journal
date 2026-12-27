import json, random, zlib, hashlib, struct
d=json.load(open('artifacts/extracted/43_Cordyceps_Transmission_solved.bin'))
p=d['modulus']; deg=d['degree']; blocks=d['blocks']; cfg=d['configuration']
def solvefl(A,bb,p):
    N=len(A); M=[A[i][:]+[bb[i]%p] for i in range(N)]
    for col in range(N):
        pv=next((i for i in range(col,N) if M[i][col]%p),None)
        if pv is None: return None
        M[col],M[pv]=M[pv],M[col]
        inv=pow(M[col][col],-1,p); M[col]=[(v*inv)%p for v in M[col]]
        for i in range(N):
            if i!=col and M[i][col]%p:
                f=M[i][col]; M[i]=[(M[i][j]-f*M[col][j])%p for j in range(N+1)]
    return [M[i][N] for i in range(N)]
def ev(co,x,p):
    v=0
    for a in reversed(co): v=(v*x+a)%p
    return v
random.seed(0)
allcoefs=[]
for bi,blk in enumerate(blocks):
    rows=[r for r in blk if r[0] is not None and r[1] is not None]
    target_good=len(rows)-5
    co=None
    for trial in range(20000):
        sub=random.sample(rows,deg+1)
        if len(set(r[0] for r in sub))<deg+1: continue
        sol=solvefl([[pow(r[0],k,p) for k in range(deg+1)] for r in sub],[r[1]%p for r in sub],p)
        if sol is None: continue
        good=sum(ev(sol,r[0],p)==r[1]%p for r in rows)
        if good==target_good:
            co=sol; print('block',bi,'good',good,'coef',co); break
    if co is None: print('FAILED block',bi); break
    allcoefs+=co
print('coefs len',len(allcoefs))
if len(allcoefs)==64:
    raw=bytes(allcoefs[:cfg['dispatch_bytes']])
    crc=zlib.crc32(raw)&0xffffffff
    print('dispatch raw',raw,'crc',crc,'expected',cfg['dispatch_crc'],'match',crc==cfg['dispatch_crc'])
    try: print('utf8',raw.decode())
    except Exception as e: print('decode err',e)
    # decrypt entry 1
    domain=cfg['domain'].encode()
    arc=d['archive']; ct=__import__('base64').b64decode(arc[0])
    ks=hashlib.shake_256(domain+struct.pack('>I',1)+raw).digest(len(ct))
    pt=bytes(a^b for a,b in zip(ct,ks))
    try:
        dec=zlib.decompress(pt); print('ENTRY1:',dec.decode()[:2000])
        open('scratch/ch43/folio01.json','wb').write(dec)
    except Exception as e: print('entry1 inflate fail',e,pt[:100])
