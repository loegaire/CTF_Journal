import sys, struct, zlib, hashlib, collections
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
# rebuild payloads quickly by importing previous script logic
N=len(D)//512
clean=[]; damaged=[]
for i in range(N):
    s=sec(i)
    if s[:4]!=b'PLF2': continue
    med=s[4]; loc=struct.unpack('>I',s[5:9])[0]; frag=s[9:25]
    ok=zlib.crc32(s[:25])&0xffffffff==struct.unpack('>I',s[25:29])[0]
    if ok: clean.append(dict(sec=i,med=med,loc=loc,frag=frag))
    else: damaged.append(dict(sec=i,med=med,loc=loc,frag=frag))
for c in clean: c['seq'],c['delta']=eval_tick(c['med'],c['loc'])
g=collections.defaultdict(list)
for c in clean: g[c['seq']].append(c)
for d_ in damaged:
    cands=[c for c in clean if ham(c['frag'],d_['frag'])<=10 and (abs(c['loc']-d_['loc'])<20 or d_['loc']>4000000 or True)]
    # careful: constrain by nearest tick when possible; just take nearest hamming within 10
    cands=[c for c in clean if ham(c['frag'],d_['frag'])<=10]
    assert len(cands)==1
    cands[0].setdefault('backups',0); cands[0]['backups']+=1
special=collections.defaultdict(list)
for c in clean:
    if c.get('backups'): special[c['seq']].append(c)
h=load_hix(); ch=chosen_hix(h); ch[23]=[r for r in h[23] if r['sec']==425][0]
payloads=[]
for seq in range(24):
    r=ch[seq]; sp=special[seq]
    for a,b in [sp,sp[::-1]]:
        p=xor(a['frag']+b['frag'], (r['prev']*2)[:32])
        if hashlib.sha256(r['s'][4:50]+p).digest()==r['sha']:
            payloads.append(p); break
    else: raise SystemExit("fail seq %d"%seq)

for seq,p in enumerate(payloads):
    tag=p[0:1]
    line=f"seq {seq:2d} tag {tag!r} first16 {p[:16].hex()} last4 {p[-4:].hex()}"
    if tag==b'D':
        idx=p[1]; sz=p[2]; data=p[3:3+sz]; crc=p[3+sz:]
        crcok=(zlib.crc32(p[:3+sz])&0xffffffff)==struct.unpack('>I',crc)[0] if len(crc)==4 else None
        line+=f" idx {idx} sz {sz} data[0:2] {data[:2].hex()} crcok {crcok} len {len(data)}"
        try:
            raw=zlib.decompress(data); line+=f" INFLATED({len(raw)}): {raw[:80]!r}"
        except Exception as e: line+=f" inflatefail {e}"
    else:
        # check crc of p[:28]
        crcok=(zlib.crc32(p[:28])&0xffffffff)==struct.unpack('>I',p[28:32])[0]
        line+=f" crc28? {crcok}"
        # try variants: 'N' + idx + size...
        line+=f" bytes1..8 {p[1:9].hex()}"
    print(line)
