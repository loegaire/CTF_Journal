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
    ff=struct.unpack('>H',ip[6:8])[0]; mf=(ff>>13)&1; fo=(ff&0x1fff)*8; proto=ip[9]
    src='.'.join(map(str,ip[12:16])); dst='.'.join(map(str,ip[16:20]))
    pkts.append(dict(t=ts-t0,src=src,dst=dst,ipid=ipid,mf=mf,off=fo,proto=proto,payload=pkt[14+ihl:14+totlen]))
groups=collections.defaultdict(list)
for p in pkts: groups[(p['src'],p['dst'],p['proto'],p['ipid'])].append(p)
print('packets',len(pkts),'groups',len(groups))
udps=[]
for key,frags in groups.items():
    end=max(f['off']+len(f['payload']) for f in frags)
    buf=bytearray(end)
    for f in frags: buf[f['off']:f['off']+len(f['payload'])]=f['payload']
    sport,dport,ulen,csum=struct.unpack('>HHHH',buf[:8])
    t=min(f['t'] for f in frags)
    udps.append(dict(t=t,src=key[0],ipid=key[3],sport=sport,dport=dport,ulen=ulen,nfrags=len(frags),payload=bytes(buf[8:ulen])))
udps.sort(key=lambda u:u['t'])
print('udps',len(udps))
lens=collections.Counter(len(u['payload']) for u in udps)
print('payload len distribution:',dict(sorted(lens.items())))
for u in udps:
    if len(u['payload']) not in (720-8,712-8,340-8, ... ) if False else False: pass
# print unusual sizes
common=lens.most_common(4)
print('common',common)
for u in udps:
    if len(u['payload']) not in [x[0] for x in common[:2]]:
        print('UNUSUAL t=%.3f ipid=%04x nfrags=%d ulen=%d plen=%d sport=%d dport=%d'%(u['t'],u['ipid'],u['nfrags'],u['ulen'],len(u['payload']),u['sport'],u['dport']))
        print('  first 200:',u['payload'][:200])
        print('  hex:',u['payload'][:80].hex())
print('\nfirst 12 udp:')
for u in udps[:12]:
    print('t=%.3f ipid=%04x nfrags=%d plen=%d'%(u['t'],u['ipid'],u['nfrags'],len(u['payload'])), u['payload'][:40].hex())
