import sys, json, random, zlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
msg40="6PLCTQLU9A4YHF6J2YMZSEPEK92T8ENGZVM5A2GXUD7E8RDHRJASLARRXL276QZVMLGLG9EQEXXV93HH9KWVPT6YAH2WPYKTGMRQ5YXJPXM8ALSQ9V8P9DN3"
prev=msg40+"|0,6,5,3,4,2,1|0100111"+"\n"+open('/home/thinh/ctf/bypassctf/scratch/21/seq40_telegraph_answer.txt').read().strip()
blocks=chain.get_seq(41,prev)
rec,files=blocks[1]; fd={n:d for n,d in files}
l=json.loads(fd['logic-samples.json'])
ex=l['examples']; ct=l['ciphertext']; crc_want=l['crc32']; W=l['width']
print("examples",len(ex),"ciphertext",len(ct),"crc",crc_want)
# monomials: constant, 8 linear, 28 quadratic
mons=[()] + [(i,) for i in range(8)] + [(i,j) for i in range(8) for j in range(i+1,8)]
print("num monomials",len(mons))
def mask_of(x):
    m=1
    for k,mon in enumerate(mons[1:],start=1):
        if len(mon)==1: v=(x>>mon[0])&1
        else: v=((x>>mon[0])&1)&((x>>mon[1])&1)
        if v: m |= 1<<k
    return m
M=[mask_of(x) for x,_ in ex]
Y=[y for _,y in ex]
def solve_gf2(rows, rhs, nv):
    basis={}
    for r,b in zip(rows,rhs):
        rr,bb=r,b
        while rr:
            p=rr.bit_length()-1
            if p in basis:
                br,bbase=basis[p]; rr^=br; bb^=bbase
            else:
                basis[p]=(rr,bb); break
        else:
            if bb: return None
    if len(basis)<nv: return None
    sol=0
    for p in sorted(basis):
        br,bb=basis[p]
        v=bb ^ ((br & sol).bit_count()&1)
        if v: sol |= 1<<p
    return sol
random.seed(11)
funcs=[]
for j in range(8):
    rhs=[(y>>j)&1 for y in Y]
    best=None
    for trial in range(4000):
        idx=random.sample(range(len(ex)), 37)
        sol=solve_gf2([M[i] for i in idx],[rhs[i] for i in idx],37)
        if sol is None: continue
        inl=sum(1 for i in range(len(ex)) if ((M[i]&sol).bit_count()&1)==rhs[i])
        if best is None or inl>best[0]:
            best=(inl,sol)
        if inl>=len(ex)-5: break
    print("bit",j,"best inliers",best[0],"of",len(ex),"errors",len(ex)-best[0])
    funcs.append(best[1])
# verify function agreement and build permutation
def eval_f(sol,x):
    m=mask_of(x)
    return (m&sol).bit_count()&1
P=[]
for x in range(256):
    y=0
    for j in range(8):
        y |= eval_f(funcs[j],x)<<j
    P.append(y)
print("permutation distinct:",len(set(P))==256)
# check errors per example: hamming distance between P[x] and observed y
errs=[(i, P[x]^y) for i,(x,y) in enumerate(ex) if P[x]!=y]
print("examples mismatching:",len(errs),"sample:",errs[:10])
# invert
inv={P[x]:x for x in range(256)}
if len(inv)==256:
    pt=bytes(inv[c] for c in ct)
    print("plaintext:",pt)
    print("ascii:",all(32<=b<127 for b in pt))
    print("crc32:",zlib.crc32(pt)&0xffffffff,"want",crc_want,"match",(zlib.crc32(pt)&0xffffffff)==crc_want)
    hexperm="".join(f"{P[x]:02x}" for x in range(256))
    ans=pt.decode('latin1')+"|"+hexperm
    print("ANSWER len",len(ans))
    print("ANSWER head:",ans[:120])
    open('/home/thinh/ctf/bypassctf/scratch/21/seq41_nonlinear_answer.txt','w').write(ans)
