import json
ge=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq13_gate-experiments.json'))
plo,phi=ge['period_range']; gates=ge['gates']
schedules={}
for gt in gates:
    obs=gt['observations']; faults=gt['faults']; want=len(obs)-faults
    cands=[]
    for p in range(plo,phi+1):
        for a in range(p):
            for s in range(1,p):
                cnt=sum(1 for t,b in obs if ((t-a)%p < s)==(b==1))
                if cnt>=want-1:
                    cands.append((cnt,p,a,s))
    cands.sort(reverse=True)
    print("gate",gt['gate'],"want",want,"top:",cands[:6])
    best=cands[0]
    assert best[0]==want
    schedules[gt['gate']]=(best[1],best[2],best[3])
print("schedules:",schedules)
import collections
print("schedule uniqueness:",collections.Counter(schedules.values()))
open('/home/thinh/ctf/bypassctf/scratch/21/gate_schedules.json','w').write(json.dumps(schedules))
