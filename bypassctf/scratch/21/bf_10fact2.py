import sys, struct, zlib, hashlib, itertools, time
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
N=len(D)//512
clean=[]
for i in range(N):
    s=sec(i)
    if s[:4]==b'PLF2' and zlib.crc32(s[:25])&0xffffffff==struct.unpack('>I',s[25:29])[0]:
        med=s[4]; loc=struct.unpack('>I',s[5:9])[0]; frag=s[9:25]
        ev=eval_tick(med,loc)
        clean.append(dict(sec=i,med=med,loc=loc,seq=ev[0],delta=ev[1],frag=frag))
frags=[r['frag'] for r in clean if r['seq']==0]
h=load_hix(); ch=chosen_hix(h); r0=ch[0]
s=r0['s']; target=r0['sha']; seq=r0['seq']; tick=r0['tick']; idb=r0['id']; prev=r0['prev']
print("target",target.hex())
variants={
 's[4:50]': s[4:50],
 's[0:50]': s[:50],
 'u32seq': struct.pack('>I',seq)+struct.pack('>I',tick)+idb+prev,
 'ascii': f"{seq}{tick}{idb.hex()}{prev.hex()}".encode(),
 'ascii_comma': f"{seq},{tick},{idb.hex()},{prev.hex()}".encode(),
}
t0=time.time()
for name,prefix in variants.items():
    hit=None
    for perm in itertools.permutations(range(10)):
        payload=b''.join(frags[i] for i in perm)
        if hashlib.sha256(prefix+payload).digest()==target:
            hit=perm; break
    print(name, "hit", hit, "elapsed", time.time()-t0)
# also try payload with length prefix u16/u32 before/after, base prefix
prefix=s[4:50]
for lp in ['>H','>I','<H']:
    n=len(frags)*16
    lpbytes=struct.pack(lp,n)
    hit=None
    for perm in itertools.permutations(range(10)):
        payload=b''.join(frags[i] for i in perm)
        if hashlib.sha256(prefix+lpbytes+payload).digest()==target: hit=perm; break
    print("lenprefix",lp,"hit",hit)
    hit=None
    for perm in itertools.permutations(range(10)):
        payload=b''.join(frags[i] for i in perm)
        if hashlib.sha256(prefix+payload+lpbytes).digest()==target: hit=perm; break
    print("lensuffix",lp,"hit",hit)
