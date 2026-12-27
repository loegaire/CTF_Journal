import struct, sys, collections, json

path=sys.argv[1]
data=open(path,'rb').read()
endian='<' if data[:4]==b'\xd4\xc3\xb2\xa1' else '>'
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
for u in udps:
    p=u['payload']
    if p[:4]==b'LDC3':
        j=p[4:]
        print('LDC3 len',len(j))
        print(j.decode('utf-8','replace'))
        print('---parsed---')
        obj=json.loads(j)
        print(json.dumps(obj,indent=1))
    if p[:4]==b'LDP3':
        print('LDP3', len(p), p.hex(), repr(p))
