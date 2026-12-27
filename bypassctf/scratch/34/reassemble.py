import struct, sys, collections, hashlib

path = sys.argv[1]
data = open(path,'rb').read()
magic = data[:4]
assert magic in (b'\xd4\xc3\xb2\xa1', b'\xa1\xb2\xc3\xd4'), magic
le = magic == b'\xd4\xc3\xb2\xa1'
endian = '<' if le else '>'
ghdr = struct.unpack(endian+'IHHiIII', data[:24])
linktype = ghdr[6]
off = 24
pkts = []
n = 0
while off + 16 <= len(data):
    ts_sec, ts_usec, incl, orig = struct.unpack(endian+'IIII', data[off:off+16])
    off += 16
    pkt = data[off:off+incl]
    off += incl
    n += 1
    if linktype != 1: raise SystemExit('linktype '+str(linktype))
    eth_type = struct.unpack('>H', pkt[12:14])[0]
    if eth_type != 0x0800: continue
    ihl = (pkt[14] & 0xf) * 4
    ip = pkt[14:14+ihl]
    totlen = struct.unpack('>H', ip[2:4])[0]
    ipid = struct.unpack('>H', ip[4:6])[0]
    flags_frag = struct.unpack('>H', ip[6:8])[0]
    mf = (flags_frag >> 13) & 1
    frag_off = (flags_frag & 0x1fff) * 8
    proto = ip[9]
    src = '.'.join(map(str, ip[12:16]))
    dst = '.'.join(map(str, ip[16:20]))
    payload = pkt[14+ihl:14+totlen]
    pkts.append(dict(n=n, src=src, dst=dst, ipid=ipid, mf=mf, off=frag_off, proto=proto, payload=payload, ts=(ts_sec,ts_usec)))

# group fragments
groups = collections.defaultdict(list)
for p in pkts:
    groups[(p['src'],p['dst'],p['proto'],p['ipid'])].append(p)

print('packets', len(pkts), 'groups', len(groups))
dgrams = []
for key, frags in groups.items():
    # check first fragment
    firsts = [f for f in frags if f['off']==0]
    if not firsts:
        print('NO FIRST', key, len(frags)); continue
    # determine total end
    end = max(f['off']+len(f['payload']) for f in frags)
    buf = bytearray(end)
    filled = bytearray(end)
    overlaps = 0
    for f in frags:
        o = f['off']; pl = f['payload']
        for i,b in enumerate(pl):
            if filled[o+i]:
                if buf[o+i] != b: overlaps += 1
            else:
                buf[o+i]=b; filled[o+i]=1
    miss = len(filled)-sum(filled)
    dgrams.append(dict(key=key, buf=bytes(buf), frags=frags, overlaps=overlaps, missing=miss, end=end))

# parse UDP
udps = []
for d in dgrams:
    buf = d['buf']
    if d['key'][2] != 17: continue
    sport, dport, ulen, csum = struct.unpack('>HHHH', buf[:8])
    payload = buf[8:ulen] if ulen <= len(buf) else buf[8:]
    udps.append(dict(src=d['key'][0], ipid=d['key'][3], sport=sport, dport=dport, ulen=ulen, buf=buf, payload=payload, overlaps=d['overlaps'], missing=d['missing'], nfrags=len(d['frags'])))

print('datagrams', len(dgrams), 'udp', len(udps))
print('overlap bytes total', sum(u['overlaps'] for u in udps), 'missing total', sum(u['missing'] for u in udps))
# group by src
bysrc = collections.defaultdict(list)
for u in udps:
    bysrc[u['src']].append(u)
for s in sorted(bysrc):
    us = bysrc[s]
    print(s, 'n_datagrams', len(us), 'sports', sorted(set(u['sport'] for u in us)), 'dports', sorted(set(u['dport'] for u in us)),
          'total_payload', sum(len(u['payload']) for u in us), 'ulen/lens', sorted(set((u['ulen'], len(u['buf'])) for u in us))[:5])
