import json, zlib, hashlib, itertools
from collections import defaultdict, Counter
d=json.load(open('scratch/ch43/folio02.json'))
def unglossed(comp,li):
    examples=comp['examples']; symbols=comp['symbols']; minL=comp['minimum_lexeme_length']; maxL=comp['maximum_lexeme_length']
    occ=defaultdict(list)
    for ex in examples:
        for sym in ex['gloss']: occ[sym].append(ex['encoded'])
    dom={}
    for s in symbols:
        sets=None
        for enc in occ[s]:
            subs=set(enc[i:j] for i in range(len(enc)) for j in range(i+minL,min(len(enc),i+maxL)+1))
            sets=subs if sets is None else (sets&subs)
            if not sets: break
        dom[s]=sets
    def splits_for(ex):
        gl=ex['gloss']; enc=ex['encoded']; L=len(enc); out=[]
        for l1 in range(minL,maxL+1):
            for l2 in range(minL,maxL+1):
                l3=L-l1-l2
                if not (minL<=l3<=maxL): continue
                w1,w2,w3=enc[:l1],enc[l1:l1+l2],enc[l1+l2:]
                if w1 in dom[gl[0]] and w2 in dom[gl[1]] and w3 in dom[gl[2]]: out.append((w1,w2,w3))
        return out
    for it in range(100):
        changed=False; allowed=defaultdict(set); empty=False
        for ex in examples:
            sp=splits_for(ex)
            if not sp: empty=True; break
            for trip in sp:
                for pos,sym in enumerate(ex['gloss']): allowed[sym].add(trip[pos])
        if empty: raise ValueError('AC empty')
        for s in symbols:
            if allowed[s] and allowed[s]!=dom[s]:
                dom[s]=dom[s]&allowed[s]; changed=True
        if not changed: break
    print('domain sizes',sorted(set(len(v) for v in dom.values())))
    if any(len(dom[s])!=1 for s in symbols):
        print('nonunique domains',{s:dom[s] for s in symbols if len(dom[s])!=1}); raise ValueError('need backtrack')
    dic={s:next(iter(dom[s])) for s in symbols}
    codes=list(dic.values())
    assert not any(a!=b and b.startswith(a) for a in codes for b in codes)
    enc2sym={v:k for k,v in dic.items()}
    enc=li['encoded']; out=[]; i=0
    while i<len(enc):
        for L in range(minL,maxL+1):
            w=enc[i:i+L]
            if w in enc2sym: out.append(enc2sym[w]); i+=L; break
        else: raise ValueError('decode fail at '+str(i))
    msg=''.join(out); crc=zlib.crc32(msg.encode())&0xffffffff
    print('msg len',len(msg),'expected',li['symbol_count'],'crc',crc,'expected',li['crc32'])
    assert len(msg)==li['symbol_count'] and crc==li['crc32']
    return msg+'|'+','.join(dic[s] for s in symbols)
def eight_lane(o):
    probes=o['probes']; channel=o['channel']; want=o.get('answer_sha256')
    print('probe samples',probes[:5],'max probe',max(max(a,b) for a,b in probes),'channel max',max(channel))
    # Assume 8-bit permutation+mask: physical sample byte b, logical byte l: l_j = b_{perm[j]} ^ mask[j]? Determine model analogous: physical[j] = logical[pi[j]] ^ m[j]
    # We need infer mapping logical -> physical from probes. Use bit correlation like Rotated Bit Bus.
    # Determine orientation: probes [logical, physical]? first 13,61.
    best_all=[]
    # try both orientations
    for orient in ['logical_first','physical_first']:
        pairs=[(a,b) if orient=='logical_first' else (b,a) for a,b in probes]
        pi=[None]*8; mask=[0]*8; total_best=0
        for j in range(8): # output physical bit j from logical bit pi[j] xor mask[j]
            scores=[]
            for k in range(8):
                for m in [0,1]:
                    cnt=sum(1 for l,p in pairs if ((((l>>k)&1)^m)==((p>>j)&1)))
                    scores.append((cnt,k,m))
            scores.sort(reverse=True)
            pi[j]=scores[0][1]; mask[j]=scores[0][2]; total_best+=scores[0][0]
        print(orient,'pi',pi,'mask',mask,'best sum',total_best,'of',len(pairs)*8)
        # check permutation
        if sorted(pi)==list(range(8)):
            # total mismatched bits
            mis=0
            for l,p in pairs:
                pred=sum(((((l>>pi[j])&1)^mask[j])<<j) for j in range(8))
                mis+=(pred^p).bit_count()
            print(orient,'total mismatches',mis,'perm ok')
            # decode channel: physical samples -> logical bytes (logical bit pi[j] = physical bit j ^ mask[j])
            logical=[]
            for s in channel:
                l=0
                for j in range(8):
                    bit=((s>>j)&1)^mask[j]
                    l|=bit<<pi[j]
                logical.append(l)
            # Hamming(7,4): positions 1..7 in low bits, data at 3,5,6,7 (MSB first); bit8 unused; at most 1 error per word
            # canonical codeword positions 1..7 zero-based 0..6; data positions 3,5,6,7 -> idx 2,4,5,6; data MSB first -> bit order d0=MSB at pos3...
            def enc_ham(nib):
                d0=(nib>>3)&1; d1=(nib>>2)&1; d2=(nib>>1)&1; d3=nib&1
                p1=d0^d1^d3; p2=d0^d2^d3; p4=d1^d2^d3
                return p1 | (p2<<1) | (d0<<2) | (p4<<3) | (d1<<4) | (d2<<5) | (d3<<6)
            nibs=[]; okdec=True
            for l in logical:
                word=l & 0x7f
                best=None
                for nib in range(16):
                    cw=enc_ham(nib); dist=(cw^word).bit_count()
                    if best is None or dist<best[0]: best=(dist,nib)
                if best[0]>1: okdec=False
                nibs.append(best[1])
            print('decode ok',okdec,'nibbles',len(nibs))
            bs=bytes((nibs[i]<<4)|nibs[i+1] for i in range(0,len(nibs),2))
            print('bytes',bs)
            if want and hashlib.sha256(bs).hexdigest()==want:
                print('SHA match!'); return bs.decode('latin1')
            elif not want and all(32<=x<127 for x in bs): return bs.decode('latin1')
    raise ValueError('eight lane failed')
answers=[]
for c in d['cryptograms']:
    o={ob['name']:ob['json'] for ob in c['observations']}
    if c['record']=='Unglossed Register': a=unglossed(o['compound-lexicon.json'],o['long-inscription.json'])
    elif c['record']=='Eight-Lane Stegogram': a=eight_lane(o['observations.json'])
    else: raise ValueError('unknown '+c['record'])
    print(c['record'],'->',a)
    answers.append(a)
open('scratch/ch43/folio02_answers.json','w').write(json.dumps(answers))
