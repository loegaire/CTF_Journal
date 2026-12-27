import json, zlib, struct, itertools
res=json.load(open('scratch/ch32/fc9_result.json'))
polys=[]
for s in res:
    polys.append((f"s{s['stream']}P",s['P']))
    polys.append((f"s{s['stream']}Q",s['Q']))
    polys.append((f"s{s['stream']}S",s['S']))
    polys.append((f"s{s['stream']}D",[ (s['P'][i]-s['Q'][i])%65539 for i in range(10)]))
    polys.append((f"s{s['stream']}T",s['Tprod']))
print('poly sizes',[(n,len(v),max(v)) for n,v in polys])
def check_blob(bs,label):
    if len(bs)<6: return
    for endian in ['big','little']:
        L=int.from_bytes(bs[:2],endian)
        if 4<=L<=len(bs)-6:
            data=bs[2:2+L]; crc=bs[2+L:2+L+4]
            if (zlib.crc32(data)&0xffffffff)==int.from_bytes(crc,'big'):
                print('CRC MATCH',label,'endian',endian,'L',L,'data',data)
                return True
            if (zlib.crc32(data)&0xffffffff)==int.from_bytes(crc,'little'):
                print('CRC MATCH LE',label,'endian',endian,'L',L,'data',data)
                return True
    return False
# restrict to degree-10 polys P,Q,S,D (4*2=8 polys)
short=[(n,v) for n,v in polys if len(v)==10]
# permute subsets of size 2..8? too many; try all 4 P/Q, all short combos chosen from 8
found=0
# 1) concat any permutation of the 4 P/Q polynomials
PQ=[p for p in polys if p[0].endswith('P') or p[0].endswith('Q')]
for perm in itertools.permutations(PQ):
    for revs in itertools.product([False,True],repeat=len(perm)):
        for endian in ['>','<']:
            bs=b''.join(b''.join(struct.pack(endian+'H',c) for c in (list(reversed(p[1])) if r else p[1])) for p,r in zip(perm,revs))
            if check_blob(bs,f'PQ perm {[p[0] for p in perm]} revs {revs} endian {endian}'): found+=1
# 2) interleave by degree: at each degree k, pick ordering perm of polys, maybe per-poly reversal means degree direction
for perm in itertools.permutations(PQ):
    for rev in [False,True]:
        for endian in ['>','<']:
            degs=range(9,-1,-1) if rev else range(10)
            bs=b''.join(struct.pack(endian+'H',p[1][k]) for k in degs for p in perm)
            if check_blob(bs,f'interleave perm {[p[0] for p in perm]} rev {rev} endian {endian}'): found+=1
# 3) subsets of size 2..5 of short polys in all permutations/orderings (sample)
import random
random.seed(0)
for k in [2,3,4]:
    for comb in itertools.combinations(short,k):
        if k==4 and len(list(itertools.combinations(short,4)))>0: pass
        for perm in itertools.permutations(comb):
            for revs in itertools.product([False,True],repeat=k):
                for endian in ['>','<']:
                    bs=b''.join(b''.join(struct.pack(endian+'H',c) for c in (list(reversed(p[1])) if r else p[1])) for p,r in zip(perm,revs))
                    if check_blob(bs,f'sub{k} perm {[p[0] for p in perm]} revs {revs} endian {endian}'): found+=1
print('total matches',found)
