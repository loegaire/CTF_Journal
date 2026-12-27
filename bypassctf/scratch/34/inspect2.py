import struct, sys, collections, binascii

path = sys.argv[1]
data = open(path,'rb').read()
endian = '<' if data[:4]==b'\xd4\xc3\xb2\xa1' else '>'
off=24; pkts=[]; n=0
while off+16<=len(data):
    ts_sec,ts_usec,incl,orig=struct.unpack(endian+'IIII',data[off:off+16]); off+=16
    pkt=data[off:off+incl]; off+=incl; n+=1
    ihl=(pkt[14]&0xf)*4; ip=pkt[14:14+ihl]
    totlen=struct.unpack('>H',ip[2:4])[0]; ipid=struct.unpack('>H',ip[4:6])[0]
    ff=struct.unpack('>H',ip[6:8])[0]; mf=(ff>>13)&1; fo=(ff&0x1fff)*8; proto=ip[9]
    src='.'.join(map(str,ip[12:16])); dst='.'.join(map(str,ip[16:20]))
    pkts.append(dict(n=n,src=src,dst=dst,ipid=ipid,mf=mf,off=fo,proto=proto,payload=pkt[14+ihl:14+totlen]))
groups=collections.defaultdict(list)
for p in pkts: groups[(p['src'],p['dst'],p['proto'],p['ipid'])].append(p)
udps=[]
for key,frags in groups.items():
    end=max(f['off']+len(f['payload']) for f in frags)
    buf=bytearray(end)
    for f in frags: buf[f['off']:f['off']+len(f['payload'])]=f['payload']
    sport,dport,ulen,csum=struct.unpack('>HHHH',buf[:8])
    udps.append(dict(src=key[0],ipid=key[3],sport=sport,dport=dport,ulen=ulen,buf=bytes(buf),payload=bytes(buf[8:ulen])))
udps.sort(key=lambda u:(u['src'],u['ipid']))

# Full message from 192.0.2.1
for u in udps:
    if u['src']=='192.0.2.1':
        print('=== 192.0.2.1 payload len',len(u['payload']),'ipid',u['ipid'])
        print(repr(u['payload']))
        print(u['payload'].decode('utf-8','replace'))

# Sample payloads from .20 and .23
for src in ['192.0.2.20','192.0.2.23']:
    us=[u for u in udps if u['src']==src]
    print('\n=== SAMPLE',src,'count',len(us))
    for u in us[:6]:
        p=u['payload']
        print('ipid %04x len %d'%(u['ipid'],len(p)), p[:80].hex(), repr(p[:80]))
