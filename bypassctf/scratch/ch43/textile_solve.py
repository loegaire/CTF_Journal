import json, base64, zlib, struct, hashlib, re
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
def mtf_decode_instrA(tokens,size):
    # expand index runs then elementwise MTF
    idxs=[]
    for cnt,idx in tokens:
        if cnt==0 or idx>=95: return None
        idxs.extend([idx]*cnt)
    if len(idxs)!=size: return None
    T=init[:]; out=bytearray()
    for idx in idxs:
        ch=T.pop(idx); out.append(ch); T.insert(0,ch)
    return bytes(out)
def mtf_decode_instrB(tokens,size):
    T=init[:]; out=bytearray()
    for cnt,idx in tokens:
        if cnt==0 or idx>=95: return None
        ch=T[idx]; out.extend([ch]*cnt); T.pop(idx); T.insert(0,ch)
    return bytes(out) if len(out)==size else None
def inv_bwt_candidates(L,size):
    # build sorted rotation table of L
    tbl=sorted(L[i:]+L[:i] for i in range(len(L)))
    return tbl
weaves=sorted(k for k in obs if k.startswith('weaves/'))
print('weaves',len(weaves))
resultsA=[]; resultsB=[]
for k in weaves:
    b=obs[k]
    if len(b)<7: continue
    crc,size,parent=struct.unpack('>IHB',b[:7])
    payload=b[7:]
    if len(payload)%2: continue
    tokens=[(payload[i],payload[i+1]) for i in range(0,len(payload),2)]
    for tag,func,res in [('A',mtf_decode_instrA,resultsA),('B',mtf_decode_instrB,resultsB)]:
        L=func(tokens,size)
        if L is None: continue
        cands=inv_bwt_candidates(L,size)
        for row in cands:
            if len(row)!=size: continue
            if row[:2].isdigit() and row[2:3]==b'|' and all(32<=x<127 for x in row):
                if zlib.crc32(row)&0xffffffff==crc:
                    res.append((k,row,crc,parent,size))
                    break
print('valid A blocks',len(resultsA),'valid B blocks',len(resultsB))
for tag,res in [('A',resultsA),('B',resultsB)]:
    print('---',tag)
    for k,row,crc,parent,size in res[:10]:
        print(k,row[:10],row[3:12],'crc',hex(crc),'parent',parent)
