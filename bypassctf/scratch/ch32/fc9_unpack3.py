import json, zlib, struct, itertools
res=json.load(open('scratch/ch32/fc9_result.json'))
d=json.load(open('artifacts/extracted/32_Salt_Lake_Cipher_solved.json'))
p=65539
# recover T,E maps for each stream
def affine_best(u,v):
    best=(0,None,None)
    for i,j in itertools.combinations(range(len(u)),2):
        if u[i]==u[j]: continue
        m=(v[j]-v[i])*pow((u[j]-u[i])%p,-1,p)%p
        c=(v[i]-m*u[i])%p
        good=[k for k in range(len(u)) if (m*u[k]+c)%p==v[k]%p]
        if len(good)>best[0]: best=(len(good),(m,c),good)
    return best
maps=[]
for si,s in enumerate(d['streams']):
    cal=s['calibration']; xs=[r[0] for r in cal]; tags=[r[1] for r in cal]; ys=[r[2] for r in cal]; es=[r[3] for r in cal]
    _,T,_=affine_best(xs,tags); _,E,_=affine_best(ys,es)
    maps.append((T,E)); print('stream',si,'T',T,'E',E)
def affine_comp(P, m, c):
    # coefficients of P(m*x+c)
    n=len(P); out=[0]*n
    from math import comb
    for k in range(n):
        # P[k]*(m x + c)^k
        for j in range(k+1):
            out[j]=(out[j]+P[k]*comb(k,j)*pow(m,j,p)*pow(c,k-j,p))%p
    return out
def affine_inv_comp(P,m,c):
    # substitute x -> (x-c)/m  i.e. P((x-c)*inv(m))
    invm=pow(m,-1,p)
    return affine_comp(P,invm,(-c*invm)%p)
def affine_out(P,m,c):
    # apply E(y)=m*y+c to output: coefficients [m*a0+c, m*a1,...]
    return [(m*P[0]+c)%p]+[(m*x)%p for x in P[1:]]
def blob(coefs,endian='>'):
    return b''.join(struct.pack(endian+'H',c) for c in coefs)
def check_blob(bs,label):
    if len(bs)<6: return False
    for endian in ['big','little']:
        L=int.from_bytes(bs[:2],endian)
        if 4<=L<=len(bs)-6:
            data=bs[2:2+L]; crc=bs[2+L:2+L+4]
            if (zlib.crc32(data)&0xffffffff)==int.from_bytes(crc,'big'):
                print('CRC MATCH',label,'lenendian',endian,'L',L,'data',data); return True
    return False
# builds candidate polys
cands=[]
for si,s in enumerate(res):
    T,E=maps[si]
    for name,P in [('P',s['P']),('Q',s['Q'])]:
        variants={
          'tag':P,
          'x_T':affine_comp(P,*T),
          'x_Tinv':affine_inv_comp(P,*T),
          'exp_tag':affine_out(P,*E),
          'exp_x_T':affine_out(affine_comp(P,*T),*E),
          'exp_Tinv':affine_out(affine_comp(P,*T),*E),
        }
        for vn,v in variants.items():
            cands.append((f's{si}{name}_{vn}',v))
# print min coeff and small values
for n,v in cands:
    small=[(i,c) for i,c in enumerate(v) if c<300]
    if small: print('SMALL',n,small,'first',v[0],'last',v[-1])
# brute force permutations of 4 polys selected with same variant across P/Q/streams? try all groups by variant
variants=['tag','x_T','x_Tinv','exp_tag','exp_x_T']
for vn in variants:
    polys=[(f's{si}{nm}',next(v for n,v in cands if n==f's{si}{nm}_{vn}')) for si in [0,1] for nm in ['P','Q']]
    for perm in itertools.permutations(polys):
        for revs in itertools.product([False,True],repeat=4):
            for endian in ['>','<']:
                bs=b''.join(blob(list(reversed(p[1])) if r else p[1],endian) for p,r in zip(perm,revs))
                check_blob(bs,f'{vn} perm {[p[0] for p in perm]} revs {revs} endian {endian}')
# also per-poly any variant (4 polys each can choose variant) - huge, sample structured: same variant for P,Q per stream but independent streams
print('done')
