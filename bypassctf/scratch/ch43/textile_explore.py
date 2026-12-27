import json, base64, zlib, struct, hashlib
from collections import Counter
d=json.load(open('scratch/ch43/folio06.json'))
c=d['cryptograms'][0]
obs={}
for o in c['observations']:
    if 'json' in o: obs[o['name']]=o['json']
    elif 'base64' in o: obs[o['name']]=base64.b64decode(o['base64'])
card=obs['archive-card.json']; cal=obs['codec-calibration.json']
print('card',card)
poss=cal['possible_characters']; wit=cal['witnesses']
print('poss len',len(poss),poss[:5],poss[-5:],'witnesses',len(wit))
init=[]
for w in wit:
    cnt=Counter(w['observations']); top=cnt.most_common()
    init.append(top[0][0])
    if len(top)>1 and top[0][1]<3: print('weak witness',w,top)
print('unique init',len(set(init)),'of',len(init),'subset?',set(init)<=set(poss),'perm?',sorted(init)==sorted(poss))
print('init first10',init[:10])
weaves=[k for k in obs if k.startswith('weaves/')]
print('weave count',len(weaves),'sample key',weaves[:3])
# inspect headers of first few
for k in sorted(weaves)[:5]:
    b=obs[k]; print(k,'len',len(b),'hex',b[:16].hex())
