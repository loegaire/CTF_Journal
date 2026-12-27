import struct, sys, collections, json, zlib, hashlib, os

PATH='/home/thinh/ctf/bypassctf/scratch/34/archive.bin'
OUT='/home/thinh/ctf/bypassctf/scratch/34/records'
os.makedirs(OUT, exist_ok=True)

def load_udps(path=PATH):
    data=open(path,'rb').read()
    endian='<' if data[:4]==b'\xd4\xc3\xb2\xa1' else '>'
    off=24; pkts=[]
    while off+16<=len(data):
        ts_sec,ts_usec,incl,orig=struct.unpack(endian+'IIII',data[off:off+16]); off+=16
        pkt=data[off:off+incl]; off+=incl
        ihl=(pkt[14]&0xf)*4; ip=pkt[14:14+ihl]
        totlen=struct.unpack('>H',ip[2:4])[0]; ipid=struct.unpack('>H',ip[4:6])[0]
        fo=(struct.unpack('>H',ip[6:8])[0]&0x1fff)*8; proto=ip[9]
        src='.'.join(map(str,ip[12:16])); dst='.'.join(map(str,ip[16:20]))
        pkts.append(dict(src=src,dst=dst,ipid=ipid,off=fo,proto=proto,payload=pkt[14+ihl:14+totlen]))
    groups=collections.defaultdict(list)
    for p in pkts: groups[(p['src'],p['dst'],p['proto'],p['ipid'])].append(p)
    udps=[]
    for key,frags in groups.items():
        end=max(f['off']+len(f['payload']) for f in frags); buf=bytearray(end)
        for f in frags: buf[f['off']:f['off']+len(f['payload'])]=f['payload']
        sport,dport,ulen,csum=struct.unpack('>HHHH',buf[:8]); p=bytes(buf[8:ulen])
        udps.append(p)
    return udps

def load():
    udps=load_udps()
    ctrl=None
    for p in udps:
        if p[:4]==b'LDC3': ctrl=json.loads(p[4:])
    byseq=collections.defaultdict(dict)
    for p in udps:
        if p[:4]!=b'LDA3': continue
        seq,part,total,ln=struct.unpack('>HHHH',p[4:12]); body=p[12:12+ln]
        crc=struct.unpack('>I',p[12+ln:12+ln+4])[0]
        if (zlib.crc32(p[:12+ln])&0xffffffff)!=crc: continue
        byseq[seq].setdefault('total',total); byseq[seq][part]=body
    return ctrl, byseq

CTRL, BYSEQ = load()
INITIAL=b'DISPATCH-E5B241C50A25B46745FF3982A11009449B701063650A22E0'

def decode_seq(seq, prev):
    ent=BYSEQ[seq]; total=ent['total']
    assert all(p in ent for p in range(total)), (seq,total)
    blob=b''.join(ent[p] for p in range(total))
    key=hashlib.shake_256(b'SR'+struct.pack('>I',seq)+prev).digest(len(blob))
    plain=bytes(a^b for a,b in zip(blob,key))
    out=zlib.decompress(plain)
    assert out[:4]==b'LNP3'
    i=4; recs=[]
    while i<len(out):
        ln=struct.unpack('<I',out[i:i+4])[0]; i+=4
        recs.append(json.loads(out[i:i+ln].decode('utf-8'))); i+=ln
    return recs

if __name__=='__main__':
    # save seq1 records
    recs=decode_seq(1, INITIAL)
    for j,r in enumerate(recs):
        fn=f'{OUT}/seq1_rec{j}.json'
        json.dump(r, open(fn,'w'), indent=1, ensure_ascii=False)
        print('saved',fn,'keys',list(r.keys()))
