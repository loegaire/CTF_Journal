import sys, struct, zlib, hashlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
h=load_hix()
print("crc search at 508:512 for seq0 candidates:")
for r in h[0]:
    s=r['s']; tv=struct.unpack('>I',s[508:512])[0]
    hits=[]
    for a in range(0,200):
        for b in (508,512):
            if b<=a: continue
            if zlib.crc32(s[a:b])&0xffffffff==tv: hits.append((a,b))
    print(" sec",r['sec'],"tv",hex(tv),"hits",hits[:5])
    # also try little endian crc
    tvle=struct.unpack('<I',s[508:512])[0]
    hitsle=[]
    for a in range(0,200):
        for b in (508,512):
            if zlib.crc32(s[a:b])&0xffffffff==tvle: hitsle.append((a,b))
    if hitsle: print("   LE hits",hitsle[:5])

# does crc32 of 86:508 equal 508:512 anywhere in all hix sectors?
cnt=0
for seq in h:
    for r in h[seq]:
        s=r['s']
        tv=struct.unpack('>I',s[508:512])[0]
        if zlib.crc32(s[86:508])&0xffffffff==tv: cnt+=1
print("records where crc32(86:508)==508:512:", cnt)

# Check all 120 hix: crc at 82 validated?
ok=sum(1 for seq in h for r in h[seq] if zlib.crc32(r['s'][:82])&0xffffffff==struct.unpack('>I',r['s'][82:86])[0])
print("crc82 ok:", ok, "/120")
# also check if bytes 86:508 look random: repeated in copies? compare copies of seq0
print("seq0 copies payload first 32:")
for r in h[0]:
    print(" sec",r['sec'],r['s'][86:118].hex())
# common bytes among 5 copies?
common=set(range(86,508))
for r in h[0]:
    pass
copies=[r['s'] for r in h[0]]
same=[i for i in range(512) if len(set(c[i] for c in copies))==1]
print("positions identical across 5 copies:", same[:100], "count", len(same))
