import struct as st, zlib, hashlib, json
from collections import defaultdict

def load(path):
    d=open(path,'rb').read(); N=len(d)//512
    R=defaultdict(lambda: defaultdict(list))
    for s in range(N):
        sec=d[s*512:(s+1)*512]
        if sec[:4]!=b'PLX4': continue
        seq,part,parts,size=st.unpack('>HHHH',sec[4:12])
        ok=st.unpack('>I',sec[12+size:16+size])[0]==(zlib.crc32(sec[:12+size])&0xffffffff)
        R[seq][part].append((ok,sec[12:12+size]))
    byseq={}
    for seq,parts in R.items():
        byseq[seq]={p:[x for x in v if x[0]][0][1] for p,v in parts.items()}
    return byseq

def decrypt(byseq, seq, prev, domain):
    data=b''.join(byseq[seq][p] for p in sorted(byseq[seq]))
    ks=hashlib.shake_256(domain+st.pack('>I',seq)+prev).digest(len(data))
    return zlib.decompress(bytes(a^b for a,b in zip(data,ks)))

def parse(plain):
    assert plain[:4]==b'PLR4', plain[:16]
    pos=4; out=[]
    while pos<len(plain):
        hl,fc=st.unpack('>II',plain[pos:pos+8]); pos+=8
        obj=json.loads(plain[pos:pos+hl]); pos+=hl
        files={}
        for i in range(fc):
            nl,sz=st.unpack('>HI',plain[pos:pos+6]); pos+=6
            name=plain[pos:pos+nl].decode(); pos+=nl
            files[name]=plain[pos:pos+sz]; pos+=sz
        out.append((obj,files))
    return out
