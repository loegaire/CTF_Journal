import sys, struct, zlib, hashlib, itertools
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
N=len(D)//512
clean=[]; damaged=[]
for i in range(N):
    s=sec(i)
    if s[:4]!=b'PLF2': continue
    med=s[4]; loc=struct.unpack('>I',s[5:9])[0]; frag=s[9:25]
    ok=zlib.crc32(s[:25])&0xffffffff==struct.unpack('>I',s[25:29])[0]
    rec=dict(sec=i,med=med,loc=loc,frag=frag,ok=ok)
    (clean if ok else damaged).append(rec)
# assign clean to seq
for r in clean:
    ev=eval_tick(r['med'],r['loc']); r['seq'],r['delta']=ev
g={}
for r in clean: g.setdefault(r['seq'],[]).append(r)
# chosen hix: chain 0..22 + sec 425 for 23
h=load_hix(); ch=chosen_hix(h); ch[23]=[r for r in h[23] if r['sec']==425][0]
assert ch[23]['sha']==D[6:38]
r0=ch[0]; s=r0['s']; prefix=s[4:50]; target=r0['sha']
frags=[r['frag'] for r in g[0]]
med0=[r for r in g[0] if r['med']==0]; med1=[r for r in g[0] if r['med']==1]
def xr(fs):
    a=bytes(16)
    for f in fs: a=xor(a,f)
    return a
def test(name,payload):
    if hashlib.sha256(prefix+payload).digest()==target: print("HIT",name,payload.hex())
    if hashlib.sha256(payload).digest()==target: print("HIT payloadonly",name)
# single fragment and pairs
for i in range(10): test(f'f{i}',frags[i])
for i in range(10):
    for j in range(10):
        if i!=j:
            test(f'f{i}|f{j}',frags[i]+frags[j])
            test(f'f{i}|f{j}|rev',frags[j]+frags[i])
# XOR aggregates
A=xr([r['frag'] for r in med0]); B=xr([r['frag'] for r in med1])
test('xorA|xorB',A+B); test('xorB|xorA',B+A)
test('xorAll',xr(frags))
test('xorA|xorA',A+A)
# maybe XOR of all 10 then concatenated? etc
# majority bit across 5 med0 and 5 med1
def maj(fs):
    out=bytearray(16)
    for k in range(16):
        v=0
        for bit in range(8):
            ones=sum((f[k]>>bit)&1 for f in fs)
            if ones>len(fs)/2: v|=1<<bit
        out[k]=v
    return bytes(out)
M0=maj([r['frag'] for r in med0]); M1=maj([r['frag'] for r in med1])
test('majA|majB',M0+M1); test('majB|majA',M1+M0)
test('majAll',maj(frags))
# sum mod 256
def sumb(fs):
    out=bytearray(16)
    for k in range(16): out[k]=sum(f[k] for f in fs)&0xff
    return bytes(out)
S0=sumb([r['frag'] for r in med0]); S1=sumb([r['frag'] for r in med1])
test('sumA|sumB',S0+S1); test('sumB|sumA',S1+S0)
print("done hypotheses")
