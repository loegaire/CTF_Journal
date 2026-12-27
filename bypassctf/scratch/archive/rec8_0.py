import json, itertools
from collections import defaultdict
d=json.load(open('scratch/archive/folio08.json'))
c=d['cryptograms'][0]; obs={o['name']:o['json'] for o in c['observations']}
comp=obs['compound-lexicon.json']; li=obs['long-inscription.json']
examples=comp['examples']; symbols=comp['symbols']; minL=comp['minimum_lexeme_length']; maxL=comp['maximum_lexeme_length']
# domains: substrings length minL..maxL appearing in every example containing symbol
dom={s:None for s in symbols}
occ=defaultdict(list)
for ex in examples:
    for sym in ex['gloss']:
        occ[sym].append(ex['encoded'])
for s in symbols:
    sets=None
    for enc in occ[s]:
        subs=set(enc[i:j] for i in range(len(enc)) for j in range(i+minL, min(len(enc),i+maxL)+1))
        sets=subs if sets is None else (sets & subs)
        if not sets: break
    dom[s]=sets
print('domain sizes', {s:len(dom[s]) for s in symbols})
# initial constraint: each example has splits with all words in domains
def splits_for(ex,dom):
    gl=ex['gloss']; enc=ex['encoded']; L=len(enc); out=[]
    for l1 in range(minL,maxL+1):
        for l2 in range(minL,maxL+1):
            l3=L-l1-l2
            if not (minL<=l3<=maxL): continue
            w1=enc[:l1]; w2=enc[l1:l1+l2]; w3=enc[l1+l2:]
            if w1 in dom[gl[0]] and w2 in dom[gl[1]] and w3 in dom[gl[2]]:
                out.append((w1,w2,w3))
    return out
# arc consistency loop
changed=True; it=0
while changed and it<50:
    it+=1; changed=False
    exsplits=[splits_for(ex,dom) for ex in examples]
    # for each symbol, allowed words = union over examples containing it of words at its positions in valid splits
    allowed=defaultdict(set)
    any_empty=False
    for ex,sp in zip(examples,exsplits):
        if not sp: any_empty=True; print('EMPTY example',ex); break
        gl=ex['gloss']
        for trip in sp:
            for pos,sym in enumerate(gl):
                allowed[sym].add(trip[pos])
    if any_empty: break
    for s in symbols:
        if allowed[s] and allowed[s]!=dom[s]:
            dom[s]=dom[s]&allowed[s]
            changed=True
    print('iter',it,'simplified' if changed else 'fixed','sizes',[len(dom[s]) for s in symbols])
# final check splits
finalsplits=[splits_for(ex,dom) for ex in examples]
print('empty after AC?',sum(1 for sp in finalsplits if not sp),'of',len(examples))
print('final domains:')
for s in symbols: print(s, sorted(dom[s]))
