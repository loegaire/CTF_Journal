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
print("n frags", len(frags))
h=load_hix(); ch=chosen_hix(h); r0=ch[0]
prefix=r0['s'][4:50]; target=r0['sha']
print("target",target.hex())

t0=time.time()
cnt=0
# test timing on first 100000
for perm in itertools.permutations(range(10)):
    payload=b''.join(frags[i] for i in perm)
    if hashlib.sha256(prefix+payload).digest()==target:
        print("HIT", perm); break
    cnt+=1
    if cnt==200000:
        print("200k time", time.time()-t0); break
