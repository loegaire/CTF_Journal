import struct, sys, collections, json, zlib, hashlib, itertools

# quick reparse
path=sys.argv[1]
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
recs=[]
for key,frags in groups.items():
    end=max(f['off']+len(f['payload']) for f in frags); buf=bytearray(end)
    for f in frags: buf[f['off']:f['off']+len(f['payload'])]=f['payload']
    sport,dport,ulen,csum=struct.unpack('>HHHH',buf[:8]); p=bytes(buf[8:ulen])
    if p[:4]!=b'LDP3': continue
    seq,part,total,ln=struct.unpack('>HHHH',p[4:12]); body=p[12:12+ln]
    crc=struct.unpack('>I',p[12+ln:12+ln+4])[0]
    assert (zlib.crc32(p[:12+ln])&0xffffffff)==crc
    recs.append(dict(seq=seq,part=part,total=total,body=body))

parts=collections.defaultdict(list)
for r in recs: parts[r['part']].append(r['body'])
print('parts:', {k:[b.hex() for b in v] for k,v in parts.items()})
anchor='020aa81df45d267af1e5b657e7082d3c73ead168487b02908f1c5c1b419aee5d'
choices=[ [parts[0][0]], parts[1], parts[2], parts[3], parts[4], parts[5] ]
for combo in itertools.product(*choices):
    blob=b''.join(combo)
    h=hashlib.sha256(blob).hexdigest()
    try:
        dec=zlib.decompress(blob)
        print('COMBO zlib OK:',dec, '| sha(comp)=',h, 'match_anchor',h==anchor, 'sha(dec)=',hashlib.sha256(dec).hexdigest(), hashlib.sha256(dec).hexdigest()==anchor)
    except Exception as e:
        print('combo fail', [c.hex()[:8] for c in combo], 'sha(comp)',h[:16], 'anchor?',h==anchor, 'err',e)
