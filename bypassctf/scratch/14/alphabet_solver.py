import re, json, base64, zlib, hashlib
from collections import Counter, defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_030.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js0=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={it['name']:it['json'] for it in js0}
card=d['card.json']; recs=d['records.json']; canon=card['canonical_alphabet']
print("canon",canon,"len",len(canon))
# infer alphabet
votes=defaultdict(Counter); conflicts=0; nex=0
for ex in card['examples']:
    raw=bytes.fromhex(ex['raw']); enc=ex['encoded']
    std=base64.b32encode(raw).decode().rstrip('=')
    if len(std)!=len(enc):
        print("length mismatch",ex,len(std),len(enc)); continue
    nex+=1
    for s,c in zip(std,enc):
        idx=canon.index(s)
        votes[idx][c]+=1
print("examples aligned",nex)
for i in range(32):
    print(i,canon[i],"votes",votes[i].most_common(5))
# choose most common
alpha=''.join(votes[i].most_common(1)[0][0] for i in range(32))
print("inferred alphabet:",alpha,"unique chars",len(set(alpha)))
# check any ambiguity
for i in range(32):
    mc=votes[i].most_common(2)
    if len(mc)>1 and mc[1][1]>0: print(" index",i,"has minority",mc)
# records validity
valid=[]; invalid=[]
for r in recs:
    c=r['content']; crc=r['crc32']
    isvalid=(zlib.crc32(c.encode('ascii'))&0xffffffff)==crc
    print("rec order",r['order'],"len",len(c),"crc valid",isvalid,"crc",crc,"calc",zlib.crc32(c.encode())&0xffffffff)
    (valid if isvalid else invalid).append(r)
print("valid",len(valid),[ (r['order'],len(r['content'])) for r in valid])
print("invalid",len(invalid),[ (r['order'],len(r['content'])) for r in invalid])
valid_sorted=sorted(valid,key=lambda r:r['order'])
joined=''.join(r['content'] for r in valid_sorted)
print("joined len",len(joined))
# map back to standard
inv={c:i for i,c in enumerate(alpha)}
try:
    std_str=''.join(canon[inv[c]] for c in joined)
except KeyError as e:
    print("unknown char",e); raise
pad=(-len(std_str))%8
std_padded=std_str+'='*pad
raw=base64.b32decode(std_padded)
print("decoded len",len(raw),"sha match",hashlib.sha256(raw[:card['size']]).hexdigest()==card['archive_sha256'], "fullsha",hashlib.sha256(raw).hexdigest()[:16])
if len(raw)>=card['size']:
    st=raw[:card['size']]
    print("sha of truncated",hashlib.sha256(st).hexdigest()==card['archive_sha256'])
    chunk=st[256:304]
    print("chunk",chunk,chunk.decode('ascii',errors='replace'))
    open('alphabet_answer.txt','w').write(chunk.decode('ascii'))
