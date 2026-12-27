import json, base64, zlib, struct, hashlib
from collections import Counter
d=json.load(open('scratch/ch43/folio06.json'))
c=d['cryptograms'][0]; obs={}
for o in c['observations']:
    if 'json' in o: obs[o['name']]=o['json']
    elif 'base64' in o: obs[o['name']]=base64.b64decode(o['base64'])
card=obs['archive-card.json']; cal=obs['codec-calibration.json']
poss=cal['possible_characters']
init=[Counter(w['observations']).most_common(1)[0][0] for w in cal['witnesses']]
assert sorted(init)==sorted(poss)
def mtf_A(tokens,size):
    idxs=[]
    for cnt,idx in tokens:
        if cnt==0 or idx>=95: return None
        idxs.extend([idx]*cnt)
    if len(idxs)!=size: return None
    T=init[:]; out=bytearray()
    for idx in idxs:
        ch=T.pop(idx); out.append(ch); T.insert(0,ch)
    return bytes(out)
def mtf_B(tokens,size):
    T=init[:]; out=bytearray()
    for cnt,idx in tokens:
        if cnt==0 or idx>=95: return None
        ch=T.pop(idx); out.extend([ch]*cnt); T.insert(0,ch)
    return bytes(out) if len(out)==size else None
def ibwt_candidates(L):
    n=len(L); table=[b'']*n
    for _ in range(n):
        table=sorted(L[i:i+1]+table[i] for i in range(n))
    return table
weaves=sorted(k for k in obs if k.startswith('weaves/'))
for tag,func in [('A',mtf_A),('B',mtf_B)]:
    valid=[]
    for k in weaves:
        b=obs[k]
        if len(b)<7: continue
        crc,size,parent=struct.unpack('>IHB',b[:7])
        if size>200: continue
        payload=b[7:]
        if len(payload)%2: continue
        tokens=[(payload[i],payload[i+1]) for i in range(0,len(payload),2)]
        L=func(tokens,size)
        if L is None: continue
        tbl=ibwt_candidates(L)
        found=None
        for row in tbl:
            if row[:2].isdigit() and row[2:3]==b'|' and all(32<=x<127 for x in row):
                if zlib.crc32(row)&0xffffffff==crc:
                    found=row; break
        if found:
            valid.append((k,found,crc,parent,size))
    print('=== interp',tag,'valid blocks',len(valid))
    for v in valid[:8]: print(v[0],v[1][:12],'crc',hex(v[2]),'parent',v[3])
    if valid:
        json.dump([(k,r.decode(),crc,parent) for k,r,crc,parent,sz in valid],open(f'scratch/ch43/textile_valid_{tag}.json','w'))
