import sys, struct, zlib, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
N=len(D)//512
clean=[]
for i in range(N):
    s=sec(i)
    if s[:4]!=b'PLF2': continue
    if zlib.crc32(s[:25])&0xffffffff != struct.unpack('>I',s[25:29])[0]: continue
    med=s[4]; loc=struct.unpack('>I',s[5:9])[0]; frag=s[9:25]
    ev=eval_tick(med,loc)
    assert ev and abs(ev[1])<=3, (i,med,loc,ev)
    clean.append(dict(sec=i,med=med,loc=loc,seq=ev[0],delta=ev[1],frag=frag))
print("clean total",len(clean))
g=collections.defaultdict(list)
for r in clean: g[r['seq']].append(r)
for seq in range(24):
    rs=g[seq]
    print(f"seq {seq:2d} n={len(rs)} meds={collections.Counter(r['med'] for r in rs)} deltas={(sorted(r['delta'] for r in rs))}")
    if seq<3:
        for r in sorted(rs, key=lambda r:(r['med'],r['delta'],r['sec'])):
            print(f"   sec {r['sec']:4d} med {r['med']} loc {r['loc']} delta {r['delta']:+d} frag {r['frag'].hex()}")
# check delta distributions per medium per seq: are they always the same multiset?
