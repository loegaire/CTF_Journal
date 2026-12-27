import json
from collections import Counter
from fractions import Fraction
d=json.load(open('scratch/archive/folio06.json'))
c=d['cryptograms'][0]; o=c['observations'][0]['json']
pl=o['partial_lengths']
print('partial count',len(pl),'None chars',[k for k,v in pl.items() if v is None])
known=[v for v in pl.values() if v is not None]
cnt=Counter(known)
print('known length counts',dict(sorted(cnt.items())),'sum symbols',len(known))
alllens=cnt.copy()
for L in o['erased_length_multiset']: alllens[L]+=1
print('all counts',dict(sorted(alllens.items())),'total',sum(alllens.values()))
kraft=sum(Fraction(cntL,2**L) for L,cntL in alllens.items())
print('kraft',kraft,float(kraft))
print('lanes',o['lanes'],'transmitted_bits len',len(o['transmitted_bits']),'burst_windows',o['burst_windows'],'burst_lengths',o['burst_lengths'],'plaintext_length',o['plaintext_length'],'crc32',o['crc32'])
print('chars sorted',''.join(sorted(pl.keys())))
