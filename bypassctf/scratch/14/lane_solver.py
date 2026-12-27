import re, json, base64, hashlib, itertools
from collections import Counter

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_029.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
card=None; lanes={}
for it in js:
    if it['name']=='card.json': card=it['json']
    elif it['name'].startswith('lanes/'):
        lanes[int(re.search(r'(\d+)\.bin',it['name']).group(1))]=base64.b64decode(it['base64'])
print("card keys",card.keys(),"size",card['size'],"width",card['width'],"faults",card['faults'])
print("calib len",len(card['calibration']))
print("lane lens",{k:len(v) for k,v in lanes.items()})
cal=[(bytes.fromhex(a),bytes.fromhex(b)) for a,b in card['calibration']]
# find pairing j(emitted col) -> k(orig pos) and mask
p={}; masks={}
for j in range(8):
    best=None
    for k in range(8):
        c=Counter(em[j]^orig[k] for orig,em in cal)
        mode,cnt=c.most_common(1)[0]
        if best is None or cnt>best[0]: best=(cnt,k,mode)
    p[j]=best[1]; masks[j]=best[2]
    print("emitted col",j,"-> orig pos",best[1],"mask",best[2],"vote",best[0],"/",len(cal))
print("permutation values",[p[j] for j in range(8)],"is perm",sorted(p.values())==list(range(8)))
# check sample matches
match_vectors=0; match_bytes=0; total_bytes=0
for orig,em in cal:
    okall=all(em[j]==orig[p[j]]^masks[j] for j in range(8))
    if okall: match_vectors+=1
    for j in range(8):
        total_bytes+=1
        if em[j]==orig[p[j]]^masks[j]: match_bytes+=1
print("calibration vectors fully matching",match_vectors,"byte matches",match_bytes,"/",total_bytes)
# reconstruct words from lanes
L=len(lanes[0]); print("lane length",L)
words=[]
for i in range(L):
    orig=[None]*8
    for j in range(8):
        orig[p[j]]=lanes[j][i]^masks[j]
    words.append(bytes(orig))
stream=b''.join(words)
print("raw stream len",len(stream),"first nonzero tail check",stream[card['size']:][:20])
st=stream[:card['size']]
print("sha match",hashlib.sha256(st).hexdigest()==card['archive_sha256'], hashlib.sha256(st).hexdigest())
print("last bytes",st[-16:])
chunk=st[256:304]
print("chunk",chunk, chunk.decode('ascii',errors='replace'))
open('lane_answer.txt','w').write(chunk.decode('ascii'))
