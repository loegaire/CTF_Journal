import json, hashlib, zlib, itertools
d=json.load(open('scratch/archive/folio01.json'))
c=d['cryptograms'][1]
obs={o['name']:o['json'] for o in c['observations']}
cap=obs['capture.json']; cal=obs['codebook-calibration.json']
def encode_hamming(nib):
    d0=(nib>>3)&1; d1=(nib>>2)&1; d2=(nib>>1)&1; d3=nib&1
    # positions zero-based 2,4,5,6 = d0,d1,d2,d3
    p1=d0^d1^d3   # pos0 covers pos2,4,6
    p2=d0^d2^d3   # pos1 covers pos2,5,6
    p4=d1^d2^d3   # pos3 covers pos4,5,6
    return [p1,p2,d0,p4,d1,d2,d3]
train=cal['training']
# verify canonical parity even
for nib,ob in train[:1]:
    cw=encode_hamming(nib); print('nib',nib,'cw',cw,'obs',ob,'diffs',[i for i in range(7) if cw[i]!=ob[i]])
# score each exported j vs canonical k and polarity
scores=[[[0,0] for k in range(7)] for j in range(7)]
for nib,ob in train:
    cw=encode_hamming(nib)
    for j in range(7):
        for k in range(7):
            for pol in [0,1]:
                if ob[j]==(cw[k]^pol): scores[j][k][pol]+=1
for j in range(7):
    best=sorted(((scores[j][k][pol],k,pol) for k in range(7) for pol in [0,1]),reverse=True)
    print('exp j',j,'top',best[:4])
# find best assignment with distinct k
import itertools
best=(0,None)
for perm in itertools.permutations(range(7)):
    total=0
    pols=[]
    for j,k in enumerate(perm):
        s0=scores[j][k][0]; s1=scores[j][k][1]
        if s1>s0: total+=s1; pols.append(1)
        else: total+=s0; pols.append(0)
    if total>best[0]: best=(total,perm,pols)
print('best assignment total',best, 'of', len(train)*7)
perm=best[1]; pols=best[2]
# check per-sample hamming distance after undo
errs=[]
for idx,(nib,ob) in enumerate(train):
    cw=encode_hamming(nib)
    # replace bit: canonical[k] corresponds to observed j where perm[j]==k => observed[j]^pol[j]
    restored=[0]*7
    for j,k in enumerate(perm): restored[k]=ob[j]^pols[j]
    dist=sum(restored[i]!=cw[i] for i in range(7))
    errs.append(dist)
from collections import Counter
print('training restored dist counts',Counter(errs))
# capture parse
planes=cap['planes']; bits=cap['bits']; wc=cap['word_count']
tag2actual={x['tag']:x['actual_plane'] for x in cal['plane_tags']}
print('planes order tagged',planes,'-> actual',[tag2actual[t] for t in planes])
# bits written plane-by-plane in tagged plane order: plane p in order list gets bits chunk p*wc:(p+1)*wc
actual_planes={}
for idx,tag in enumerate(planes):
    chunk=bits[idx*wc:(idx+1)*wc]
    actual_planes[tag2actual[tag]]=chunk
assert set(actual_planes)==set(range(7))
# reconstruct words: exported bit order = actual_plane 0..6
words=[]
for w in range(wc):
    word=[int(actual_planes[ap][w]) for ap in range(7)]
    words.append(word)
def ham_decode(word):
    # word canonical 7 bits possibly <=1 error; nearest codeword
    best=None
    for nib in range(16):
        cw=encode_hamming(nib)
        dist=sum(cw[i]!=word[i] for i in range(7))
        if best is None or dist<best[0]: best=(dist,nib,cw)
    return best
nibbles=[]; distcnt=Counter()
for w in words:
    restored=[0]*7
    for j,k in enumerate(perm): restored[k]=w[j]^pols[j]
    dist,nib,cw=ham_decode(restored)
    distcnt[dist]+=1
    nibbles.append(nib)
print('capture decode dist counts',distcnt)
# pack nibbles to bytes: try MSB-first pairs
for name,fn in [
    ('msb_pairs',lambda: bytes([(nibbles[i]<<4)|nibbles[i+1] for i in range(0,len(nibbles),2)])),
    ('lsb_pairs',lambda: bytes([(nibbles[i+1]<<4)|nibbles[i] for i in range(0,len(nibbles),2)])),
]:
    bs=fn()
    msg=bs[:-4]; crc=bs[-4:]
    ok=(zlib.crc32(msg)&0xffffffff)==int.from_bytes(crc,'big')
    print(name,'len',len(bs),'crc ok',ok,'crc calc',hex(zlib.crc32(msg)&0xffffffff),'stored',crc.hex())
    if ok:
        print('MSG repr',msg)
        print('MSG ascii',''.join(chr(b) if 32<=b<127 else '.' for b in msg))
        anss=f"{msg.decode('ascii',errors='replace')}|{','.join(map(str,perm))}|{''.join(map(str,pols))}"
        print('ANSWER',anss)
        open('scratch/archive/rec1_1_answer.txt','w').write(anss)
json.dump({'perm':perm,'pols':pols,'nibbles':nibbles},open('scratch/archive/rec1_1_state.json','w'))
