import struct, sys, collections, json, zlib, hashlib, itertools

path = sys.argv[1]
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
for s in frames:
    assert sorted(frames[s])==list(range(106)), (s, sorted(frames[s])[:5], len(frames[s]))
    print('stream',s,'chunks ok; total len', sum(len(b) for b in frames[s].values()))

def xor_mask(body, mask, start):
    out=bytearray(len(body))
    for i,b in enumerate(body):
        out[i]=b ^ mask[(start+i)%8]
    return bytes(out)

def try_decode(stream, mask, start_mode, cont=False):
    chunks=[frames[stream][L] for L in range(106)]
    if cont:
        # continuous mask across whole stream starting at 0
        streambytes=b''.join(chunks); return xor_mask(streambytes,mask,0)
    out=bytearray()
    for L,ch in enumerate(chunks):
        if start_mode=='chunkmod8': st=L%8
        elif start_mode=='byteoffmod8': st=(L*640)%8
        elif start_mode=='zero': st=0
        elif start_mode=='chunkmod9': st=L%9
        out+=xor_mask(ch,mask,st)
    return bytes(out)

cal=flows[0]['calibration']
print('cal len',len(cal))
# try candidates on stream 0
hits=[]
cand_masks=[]
for k,(a,b) in enumerate(cal):
    A=bytes.fromhex(a); B=bytes.fromhex(b)
    cand_masks.append((f'cal{k}[0]',A)); cand_masks.append((f'cal{k}[1]',B)); cand_masks.append((f'cal{k}[xor]',bytes(x^y for x,y in zip(A,B))))
for name,mask in cand_masks:
    for sm in ['chunkmod8','byteoffmod8','zero','chunkmod9']:
        for cont in [False,True]:
            if cont and sm!='zero': continue
            dec=try_decode(0,mask,sm,cont)
            sha=hashlib.sha256(dec).hexdigest()
            if sha==flows[0]['sha256']:
                hits.append((name,sm,cont,dec))
                print('HIT', name, sm, cont)
print('hits', len(hits))
