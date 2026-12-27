import sys, struct, zlib, hashlib, itertools, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
recs,repairs=load_plf()
cl=cluster_seq(recs)
h=load_hix(); ch=chosen_hix(h)

# byte frequency across all fragments
allf=[]
for seq in cl:
    for c in cl[seq]:
        allf.append(c[0]['frag'])
print("num fragments",len(allf))
b=collections.Counter()
for f in allf: b.update(f)
print("byte min/max freq", min(b.values()), max(b.values()), "distinct", len(b))

# for seq0: XOR of all 10 clusters, XOR of med0, med1
seq=0
cls=cl[seq]
med0=[c[0]['frag'] for c in cls if c[0]['med']==0]
med1=[c[0]['frag'] for c in cls if c[0]['med']==1]
def xorall(fs):
    r=bytes(16)
    for f in fs: r=xor(r,f)
    return r
print("med0 xor", xorall(med0).hex())
print("med1 xor", xorall(med1).hex())
print("all xor", xorall(med0+med1).hex())
# pairwise xor between med0 and med1 chunks: any zlib/ascii?
for a in med0:
    for b2 in med1:
        x=xor(a,b2)
        if x[0] in (0x78,0x44,0x4e,0x7b) or all(32<=c<127 for c in x[:4]):
            print("pairok", x.hex())
# also check if any fragment xor prev yields ascii/zlib
for f in med0+med1:
    x=xor(f, b'\0'*16)
# check HIX2 id relations
for seq in range(5):
    r=ch[seq]
    print("seq",seq,"id",r['id'].hex(),"tick",r['tick'],"sha",r['sha'].hex()[:16])
# is id = hash of something simple?
r=ch[0]
for name,val in [('sha',r['sha']),('payload?',r['s'][86:508])]:
    for alg in ['md5','sha1','sha256','sha512']:
        hh=getattr(hashlib,alg)(val).digest()
        if hh[:8]==r['id'] or hh[-8:]==r['id']: print("id =",alg,name)
# maybe id = first 8 bytes of sha256(seq bytes)
for enc in [struct.pack('>H',0), b'0', struct.pack('>I',0), b'HIX2'+struct.pack('>H',0)+struct.pack('>I',190000)]:
    if hashlib.sha256(enc).digest()[:8]==r['id']: print("id = sha256 of",enc)
# print ids for all seqs to inspect patterns
for seq in range(24):
    r=ch[seq] if seq<23 else h[23][0]
    print(seq, r['id'].hex(), r['tick'])
