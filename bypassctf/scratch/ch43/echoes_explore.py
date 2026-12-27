import json, base64, struct, zlib, hashlib
from collections import defaultdict
d=json.load(open('scratch/ch43/folio06.json'))
c=d['cryptograms'][1]; obs={}
for o in c['observations']:
    if 'json' in o: obs[o['name']]=o['json']
    elif 'base64' in o: obs[o['name']]=base64.b64decode(o['base64'])
card=obs['directory-card.json']; print('card',card)
frags=sorted(k for k in obs if k.startswith('fragments/'))
print('fragments count',len(frags),'first len',len(obs[frags[0]]),'hex',obs[frags[0]][:24].hex())
def decode_frag(b, rev):
    if len(b)<8: return None
    if rev=='A':
        parent=b[0]; ordinal=b[1]; plen=struct.unpack('<H',b[2:4])[0]; crc=struct.unpack('<I',b[4:8])[0]; pair_mode='cv'
    else:
        crc=struct.unpack('>I',b[0:4])[0]; ordinal=b[4]; parent=b[5]; plen=struct.unpack('>H',b[6:8])[0]; pair_mode='vc'
    if len(b)!=8+plen: return None
    key=(parent ^ ((ordinal*29)&255))&255
    payload=bytes(x^key for x in b[8:])
    if len(payload)%2: return None
    expanded=bytearray()
    for i in range(0,len(payload),2):
        if pair_mode=='cv': c0,v=payload[i],payload[i+1]
        else: v,c0=payload[i],payload[i+1]
        if c0==0: return None
        expanded.extend([v]*c0)
    # undo XOR-delta
    pt=bytearray(); prev=0
    for x in expanded:
        p=x^prev; pt.append(p); prev=p
    if zlib.crc32(pt)&0xffffffff != crc: return None
    return {'rev':rev,'parent':parent,'ordinal':ordinal,'crc':crc,'plain':bytes(pt)}
cands=[]; byfile={}
for k in frags:
    b=obs[k]; cs=[]
    for rev in ['A','B']:
        r=decode_frag(b,rev)
        if r: r['file']=k; cs.append(r)
    if cs: byfile[k]=cs
    cands+=cs
print('total candidates',len(cands),'files with candidates',len(byfile),'files multi',sum(1 for v in byfile.values() if len(v)>1))
for k,v in list(byfile.items())[:15]:
    print(k,[(r['rev'],r['parent'],r['ordinal'],hex(r['crc']),len(r['plain']),r['plain'][:30]) for r in v])
# ordinals distribution
from collections import Counter
print('ordinal counts',Counter(r['ordinal'] for r in cands))
print('terminal crc among cands?',any(r['crc']==card['terminal_crc32'] for r in cands))
print('candidate crc low bytes',Counter(r['crc']&0xff for r in cands).most_common(10))
