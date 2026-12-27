import struct, sys, collections, json, zlib, hashlib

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
udps.sort(key=lambda u:(u['src'],))

# orchestrator json
ctrl=None
for u in udps:
    if u['src']=='192.0.2.1':
        p=u['payload']
        assert p[:7]==b'SRCTRL9'
        ctrl=json.loads(p[8:])  # after 'SRCTRL9\x00'
print('ctrl flows:', [(f['stream'],f['src'],f['first_seq'],f['epoch'],f['length'],f['sha256'][:12]) for f in ctrl['flows']])
print('compressed_bytes', ctrl['compressed_bytes'], 'archive_sha256', ctrl['archive_sha256'])

flows={f['stream']:f for f in ctrl['flows']}
frames=collections.defaultdict(list)
badcrc=0; badmagic=0
for u in udps:
    if u['src']=='192.0.2.1': continue
    p=u['payload']
    if p[:3]!=b'SR9': badmagic+=1; continue
    stream=p[3]; seq=struct.unpack('>H',p[4:6])[0]; epoch=p[6]; blen=struct.unpack('>H',p[7:9])[0]
    if 9+blen+4 != len(p):
        print('LEN MISMATCH',u['src'],stream,seq,epoch,blen,len(p)); 
    body=p[9:9+blen]; crc=struct.unpack('>I',p[9+blen:9+blen+4])[0]
    calc=zlib.crc32(p[:9+blen]) & 0xffffffff
    if calc!=crc: badcrc+=1
    frames[stream].append(dict(src=u['src'],seq=seq,epoch=epoch,body=body,crc_ok=calc==crc))
print('bad magic', badmagic, 'bad crc', badcrc, 'total frames', sum(len(v) for v in frames.values()))

for s in sorted(frames):
    f=flows[s]
    fr=frames[s]
    epochs=collections.Counter(x['epoch'] for x in fr)
    crcok=collections.Counter(x['crc_ok'] for x in fr)
    seqs=[x['seq'] for x in fr]
    dupseq=collections.Counter(seqs)
    dups=sum(v-1 for v in dupseq.values() if v>1)
    print('\nstream',s,'frames',len(fr),'epochs',dict(epochs),'crcok',dict(crcok),'unique_seqs',len(dupseq),'dup_frames',dups)
    print('  first_seq',f['first_seq'],'accepted epoch',f['epoch'],'expected length',f['length'],'sha',f['sha256'][:16])
    # accepted frames
    acc=[x for x in fr if x['epoch']==f['epoch'] and x['crc_ok']]
    print('  accepted frames before dedup',len(acc),'unique seqs',len(set(x['seq'] for x in acc)))
    # check seq continuity
    idx=sorted(set((x['seq']-f['first_seq'])%65536 for x in acc))
    print('  logical idx min..max', (idx[0],idx[-1]) if idx else None, 'count',len(idx),'missing count', (idx[-1]-idx[0]+1)-len(idx) if idx else None)
    # body length distribution
    bl=collections.Counter(len(x['body']) for x in acc)
    print('  body lens', dict(bl))
