import struct, sys, collections, json, zlib, hashlib

path=sys.argv[1]
data=open(path,'rb').read()
endian='<' if data[:4]==b'\xd4\xc3\xb2\xa1' else '>'
off=24; pkts=[]; t0=None
while off+16<=len(data):
    ts_sec,ts_usec,incl,orig=struct.unpack(endian+'IIII',data[off:off+16]); off+=16
    pkt=data[off:off+incl]; off+=incl
    ts=ts_sec+ts_usec/1e6
    if t0 is None: t0=ts
    ihl=(pkt[14]&0xf)*4; ip=pkt[14:14+ihl]
    totlen=struct.unpack('>H',ip[2:4])[0]; ipid=struct.unpack('>H',ip[4:6])[0]
    fo=(struct.unpack('>H',ip[6:8])[0]&0x1fff)*8; proto=ip[9]
    src='.'.join(map(str,ip[12:16])); dst='.'.join(map(str,ip[16:20]))
    pkts.append(dict(t=ts-t0,src=src,dst=dst,ipid=ipid,off=fo,proto=proto,payload=pkt[14+ihl:14+totlen]))
groups=collections.defaultdict(list)
for p in pkts: groups[(p['src'],p['dst'],p['proto'],p['ipid'])].append(p)
udps=[]
for key,frags in groups.items():
    end=max(f['off']+len(f['payload']) for f in frags); buf=bytearray(end)
    for f in frags: buf[f['off']:f['off']+len(f['payload'])]=f['payload']
    sport,dport,ulen,csum=struct.unpack('>HHHH',buf[:8]); p=bytes(buf[8:ulen])
    udps.append(dict(t=min(f['t'] for f in frags),payload=p))

# control
ctrl=None
for u in udps:
    p=u['payload']
    if p[:4]==b'LDC3': ctrl=json.loads(p[4:])
print('ctrl count',ctrl['count'],'domain',ctrl['domain'],'anchor',ctrl['anchor_sha256'])

# LDA3 valid records
byseq=collections.defaultdict(dict)
for u in udps:
    p=u['payload']
    if p[:4]!=b'LDA3': continue
    seq,part,total,ln=struct.unpack('>HHHH',p[4:12]); body=p[12:12+ln]
    crc=struct.unpack('>I',p[12+ln:12+ln+4])[0]
    if (zlib.crc32(p[:12+ln])&0xffffffff)!=crc: continue
    byseq[seq].setdefault('total',total)
    assert byseq[seq]['total']==total
    if part in byseq[seq]: assert byseq[seq][part]==body
    byseq[seq][part]=body

def dec_seq(seq, prev):
    ent=byseq[seq]; total=ent['total']
    assert all(p in ent for p in range(total)), (seq,total)
    blob=b''.join(ent[p] for p in range(total))
    key=hashlib.shake_256(b'SR'+struct.pack('>I',seq)+prev).digest(len(blob))
    plain=bytes(a^b for a,b in zip(blob,key))
    try:
        return zlib.decompress(plain), len(blob)
    except Exception as e:
        return None, len(blob)

# candidate initial strings
cands=[b'DISPATCH-E5B241C50A25B46745FF3982A11009449B701063650A22E0', b'recovered dispatch']
for c in cands:
    out,bl=dec_seq(1,c)
    print('initial cand',c[:30],'blob len',bl,'->', 'OK' if out else 'FAIL', (out[:80] if out else ''))

def parse_lnp3(data):
    assert data[:4]==b'LNP3', data[:16]
    i=4; recs=[]
    while i<len(data):
        ln=struct.unpack('<I',data[i:i+4])[0]; i+=4
        recs.append(data[i:i+ln]); i+=ln
    return recs

# decode full chain
prev=b'DISPATCH-E5B241C50A25B46745FF3982A11009449B701063650A22E0'
allrecs=[]
for seq in range(1, ctrl['count']+1):
    out,bl=dec_seq(seq,prev)
    if out is None:
        print('FAIL at seq',seq,'prev',prev[:80]); break
    try:
        recs=parse_lnp3(out)
    except Exception as e:
        print('LNP3 parse fail seq',seq,out[:100],e); break
    print('\n=== seq %d blob %d decoded %d records %d'%(seq,bl,len(out),len(recs)))
    for j,r in enumerate(recs):
        print(' rec%d[%d]: %s'%(j,len(r),r.decode('utf-8','replace')))
        allrecs.append(r)
    # figure out next prev
    prev=b'\n'.join(allrecs)  # placeholder? need answer field
    print('PREV_CANDIDATE_LEN',len(prev))
