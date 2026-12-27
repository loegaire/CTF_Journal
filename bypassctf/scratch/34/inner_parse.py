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
    ff=struct.unpack('>H',ip[6:8])[0]; fo=(ff&0x1fff)*8; proto=ip[9]
    src='.'.join(map(str,ip[12:16])); dst='.'.join(map(str,ip[16:20]))
    pkts.append(dict(t=ts-t0,src=src,dst=dst,ipid=ipid,off=fo,proto=proto,payload=pkt[14+ihl:14+totlen]))
groups=collections.defaultdict(list)
for p in pkts: groups[(p['src'],p['dst'],p['proto'],p['ipid'])].append(p)
udps=[]
for key,frags in groups.items():
    end=max(f['off']+len(f['payload']) for f in frags)
    buf=bytearray(end)
    for f in frags: buf[f['off']:f['off']+len(f['payload'])]=f['payload']
    sport,dport,ulen,csum=struct.unpack('>HHHH',buf[:8])
    t=min(f['t'] for f in frags)
    udps.append(dict(t=t,ipid=key[3],payload=bytes(buf[8:ulen])))
udps.sort(key=lambda u:u['t'])

recs=[]
bad=[]
for u in udps:
    p=u['payload']
    if p[:3]!=b'LDA' and p[:3]!=b'LDP':
        print('other',p[:10]); continue
    magic=p[:4].decode(); seq,part,total,ln=struct.unpack('>HHHH',p[4:12])
    body=p[12:12+ln]; crc=struct.unpack('>I',p[12+ln:12+ln+4])[0]
    calc=zlib.crc32(p[:12+ln])&0xffffffff
    recs.append(dict(t=u['t'],ipid=u['ipid'],magic=magic,seq=seq,part=part,total=total,ln=ln,body=body,crc=crc,crc_ok=calc==crc,plen=len(p)))
print('total records',len(recs),'crc ok',sum(r['crc_ok'] for r in recs),'bad',sum(not r['crc_ok'] for r in recs))
for r in recs:
    if not r['crc_ok']:
        print('BAD CRC', r['magic'], 'seq',r['seq'],'part',r['part'],'total',r['total'],'len',r['ln'],'t=%.3f'%r['t'])

# LDP3 analysis
ldp=[r for r in recs if r['magic']=='LDP3']
print('\nLDP3 records:',len(ldp))
for r in sorted(ldp,key=lambda r:r['part']):
    print(' part %d total %d len %d crc_ok %s t=%.3f ipid=%04x body=%s'%(r['part'],r['total'],r['ln'],r['crc_ok'],r['t'],r['ipid'],r['body'].hex()))
# try zlib decode part 0 body
for r in ldp:
    if r['part']==0:
        try: print('LDP3 part0 zlib ->', zlib.decompress(r['body']))
        except Exception as e: print('part0 zlib err',e)

# LDA3 analysis
lda=[r for r in recs if r['magic']=='LDA3']
print('\nLDA3 records total',len(lda))
byseq=collections.defaultdict(list)
for r in lda: byseq[r['seq']].append(r)
for seq in sorted(byseq):
    rs=byseq[seq]
    good=[r for r in rs if r['crc_ok']]
    totals=collections.Counter(r['total'] for r in rs)
    parts_all=collections.defaultdict(list)
    for r in rs: parts_all[r['part']].append(r)
    dups={p:len(v) for p,v in parts_all.items() if len(v)>1}
    print('seq %d: nrec %d good %d totals %s parts %d/%d dups %s lens %s'%(
        seq,len(rs),len(good),dict(totals),len(parts_all),max(totals),dups,
        sorted(collections.Counter(r['ln'] for r in rs).items())))
