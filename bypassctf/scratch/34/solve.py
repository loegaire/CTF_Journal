import struct, sys, collections, json, zlib, hashlib

path = sys.argv[1]
outdir = sys.argv[2]
data = open(path,'rb').read()
endian = '<' if data[:4]==b'\xd4\xc3\xb2\xa1' else '>'
off=24; pkts=[]
while off+16<=len(data):
    ts_sec,ts_usec,incl,orig=struct.unpack(endian+'IIII',data[off:off+16]); off+=16
    pkt=data[off:off+incl]; off+=incl
    ihl=(pkt[14]&0xf)*4; ip=pkt[14:14+ihl]
    totlen=struct.unpack('>H',ip[2:4])[0]; ipid=struct.unpack('>H',ip[4:6])[0]
    ff=struct.unpack('>H',ip[6:8])[0]; fo=(ff&0x1fff)*8; proto=ip[9]
    src='.'.join(map(str,ip[12:16])); dst='.'.join(map(str,ip[16:20]))
    pkts.append(dict(src=src,dst=dst,ipid=ipid,off=fo,proto=proto,payload=pkt[14+ihl:14+totlen]))
groups=collections.defaultdict(list)
for p in pkts: groups[(p['src'],p['dst'],p['proto'],p['ipid'])].append(p)
udps=[]
for key,frags in groups.items():
    end=max(f['off']+len(f['payload']) for f in frags)
    buf=bytearray(end)
    for f in frags: buf[f['off']:f['off']+len(f['payload'])]=f['payload']
    sport,dport,ulen,csum=struct.unpack('>HHHH',buf[:8])
    udps.append(dict(src=key[0],sport=sport,payload=bytes(buf[8:ulen])))
ctrl=None
for u in udps:
    if u['src']=='192.0.2.1':
        assert u['payload'][:7]==b'SRCTRL9'
        ctrl=json.loads(u['payload'][8:])
flows={f['stream']:f for f in ctrl['flows']}

frames=collections.defaultdict(dict)
for u in udps:
    if u['src']=='192.0.2.1': continue
    p=u['payload']; stream=p[3]; seq=struct.unpack('>H',p[4:6])[0]; epoch=p[6]; blen=struct.unpack('>H',p[7:9])[0]
    body=p[9:9+blen]; crc=struct.unpack('>I',p[9+blen:9+blen+4])[0]
    if (zlib.crc32(p[:9+blen])&0xffffffff)!=crc: continue
    f=flows[stream]
    if epoch!=f['epoch']: continue
    L=(seq-f['first_seq'])%65536
    frames[stream][L]=body

def decoded(stream):
    f=flows[stream]
    # calibrated mask = xor of pair values (all pairs agree)
    masks=set(bytes(x^y for x,y in zip(bytes.fromhex(a),bytes.fromhex(b))) for a,b in f['calibration'])
    assert len(masks)==1, masks
    mask=masks.pop()
    out=bytearray()
    for L in range(106):
        ch=frames[stream][L]
        st=L%8
        out += bytes(b ^ mask[(st+i)%8] for i,b in enumerate(ch))
    assert len(out)==f['length'], (len(out),f['length'])
    assert hashlib.sha256(out).hexdigest()==f['sha256'], 'digest mismatch stream %d'%stream
    print('stream',stream,'decoded len',len(out),'sha256 OK',f['sha256'][:16],'mask',mask.hex())
    return bytes(out)

streams=[decoded(s) for s in range(7)]
# round robin interleave
inter=bytearray()
maxlen=max(len(s) for s in streams)
for i in range(maxlen):
    for s in streams:
        if i<len(s): inter.append(s[i])
print('interleaved',len(inter),'expected',ctrl['compressed_bytes'])
assert len(inter)==ctrl['compressed_bytes']
comp=bytes(inter)
open(outdir+'/interleaved.bin','wb').write(comp)
raw=zlib.decompress(comp)
print('inflated',len(raw),'archive_sha256',hashlib.sha256(raw).hexdigest(),'expected',ctrl['archive_sha256'])
assert hashlib.sha256(raw).hexdigest()==ctrl['archive_sha256']
open(outdir+'/archive.bin','wb').write(raw)
print('first 64 bytes:',raw[:64])
