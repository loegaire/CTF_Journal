import sys, struct, zlib, hashlib
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
N=len(D)//512
# CLK2/PLF2 crc after header
for kind,hl in [(b'CLK2',13),(b'PLF2',25)]:
    tot=ok=0; ex=[]
    for i in range(N):
        s=sec(i)
        if s[:4]!=kind: continue
        tot+=1
        if zlib.crc32(s[:hl])&0xffffffff==struct.unpack('>I',s[hl:hl+4])[0]:
            ok+=1; ex.append(i)
    print(kind,"crc after header:",ok,"/",tot, ex[:5])
    # also try crc over header without magic
    ok2=0
    for i in range(N):
        s=sec(i)
        if s[:4]!=kind: continue
        if zlib.crc32(s[4:hl])&0xffffffff==struct.unpack('>I',s[hl:hl+4])[0]: ok2+=1
    print("   crc over s[4:hl]:",ok2)

h=load_hix(); ch=chosen_hix(h); r=ch[0]; s=r['s']; target=r['sha']
print("target seq0", target.hex())
prefix=s[4:50]
prefixes={'s[4:50]':prefix, 's[0:50]':s[:50], 'seq|tick|id|prev_ascii':None}
hits=[]
for a in range(0,120):
    for b in range(a+1,513):
        if hashlib.sha256(prefix+s[a:b]).digest()==target:
            hits.append((a,b))
print("slice hits prefix s[4:50]:",hits)
# try across all 5 seq0 copies with prefix of that copy
for r2 in h[0]:
    s2=r2['s']; pre=s2[4:50]; t2=r2['sha']; ff=[]
    for a in range(0,120):
        for b in range(a+1,513):
            if hashlib.sha256(pre+s2[a:b]).digest()==t2: ff.append((a,b))
    print("copy sec",r2['sec'],"slice hits:",ff[:5])
