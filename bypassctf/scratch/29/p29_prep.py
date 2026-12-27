import json
from collections import defaultdict
j=json.load(open('rec14_art1_0_schedule.json'))
jobs=j['jobs']; crews=j['crews']; fees=j['fees']; init=j['initial_travel']; tt=j['transfer_time']; tf=j['transfer_fee']; tc=j['travel_charge']
N=len(jobs); C=len(crews)
print("equipment:",[i for i,x in enumerate(jobs) if x['equipment']])
triples=defaultdict(list)
for ci,cr in enumerate(crews):
    for a in range(N):
        if fees[ci][a] is None: continue
        s1=max(jobs[a]['earliest'], cr['ready']+init[ci][a]); f1=s1+jobs[a]['duration']
        if f1>jobs[a]['latest_finish']: continue
        for b in range(N):
            if b==a or fees[ci][b] is None: continue
            s2=max(jobs[b]['earliest'], f1+tt[a][b]); f2=s2+jobs[b]['duration']
            if f2>jobs[b]['latest_finish']: continue
            cost=fees[ci][a]+fees[ci][b]+tf[a][b]+init[ci][a]*tc
            eq=[]
            if jobs[a]['equipment']: eq.append((s1,f1,a))
            if jobs[b]['equipment']: eq.append((s2,f2,b))
            triples[ci].append(dict(a=a,b=b,s1=s1,f1=f1,s2=s2,f2=f2,cost=cost,eq=tuple(eq)))
for ci in range(C):
    print("crew",ci,"feasible triples",len(triples[ci]))
print("total triples",sum(len(v) for v in triples.values()))
# job coverage per crew position
import collections
for ci in range(C):
    pos1=collections.Counter(t['a'] for t in triples[ci]); pos2=collections.Counter(t['b'] for t in triples[ci])
    print("crew",ci,"as first",dict(pos1),"as second",dict(pos2))
# global: which jobs can be first/second anywhere
allfirst=collections.Counter(t['a'] for v in triples.values() for t in v)
allsecond=collections.Counter(t['b'] for v in triples.values() for t in v)
print("first job counts",dict(allfirst))
print("second job counts",dict(allsecond))
