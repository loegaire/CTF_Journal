import sys, struct, zlib, hashlib, collections, json
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *

def load_plx():
    by=collections.defaultdict(list)
    for i in range(N):
        s=sec(i)
        if s[:4]!=b'PLX4': continue
        seq,part,parts,size=struct.unpack('>HHHH',s[4:12])
        data=s[12:12+size]; crc=s[12+size:16+size]
        if zlib.crc32(s[:12+size])&0xffffffff!=struct.unpack('>I',crc)[0]:
            continue
        by[seq].append((part,parts,bytes(data),i))
    return by

def decrypt_plx_seq(by, seq, prev):
    parts=by[seq]
    parts_sorted=sorted(parts)
    assert parts_sorted[0][0]==0 and [p[0] for p in parts_sorted]==list(range(len(parts_sorted)))
    assert all(p[1]==len(parts_sorted) for p in parts_sorted), (seq,[p[1] for p in parts_sorted])
    ct=b''.join(p[2] for p in parts_sorted)
    ks=hashlib.shake_256(b'AT'+struct.pack('>I',seq)+prev.encode()).digest(len(ct))
    raw=bytes(a^b for a,b in zip(ct,ks))
    return zlib.decompress(raw)

def parse_plr4(raw):
    header_length,file_count=struct.unpack('>II',raw[:8])
    hdr=raw[8:8+header_length]
    jh=json.loads(hdr)
    off=8+header_length
    files=[]
    for _ in range(file_count):
        nl,size=struct.unpack('>HI',raw[off:off+6]); off+=6
        name=raw[off:off+nl].decode(); off+=nl
        data=raw[off:off+size]; off+=size
        files.append((name,data))
    return jh,files,off,len(raw)

if __name__=='__main__':
    by=load_plx()
    print("plx seqs:", len(by), "total parts", sum(len(v) for v in by.values()))
    print("parts per seq histogram:", collections.Counter(len(v) for v in by.values()))
    dispatch='DISPATCH-84FB9CCE9CC18DAB6F7C19E1EE1869C4F111ABEA6723CC54'
    raw=decrypt_plx_seq(by,1,dispatch)
    print("seq1 raw len",len(raw))
    jh,files,off,total=parse_plr4(raw)
    print("header keys:",list(jh.keys()))
    print(json.dumps(jh,indent=1)[:2000])
    print("files:",[(n,len(d),d[:60]) for n,d in files])
    print("consumed",off,"of",total)
    open('/home/thinh/ctf/bypassctf/scratch/21/seq01.json','w').write(json.dumps(jh,indent=1))
