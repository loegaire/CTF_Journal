import json, hashlib
from collections import Counter, defaultdict
j=json.load(open('rec14_art0_0_observations.json'))
cal=j['calibration']; logs=j['logs']
MOD=10007
byc=defaultdict(list)
for c,g,l in cal: byc[c].append((g,l))
# fit per clock
clocks={}
for c,ents in sorted(byc.items()):
    scores=Counter()
    for a in range(2,8):
        for g,l in ents:
            b=(l - a*g) % MOD
            scores[(a,b)]+=1
    best=scores.most_common(3)
    print(c, "n=",len(ents), "top:",best)
    (a,b),cnt=best[0]
    assert cnt>=len(ents)-3
    clocks[c]=(a,b)
    for g,l in ents:
        if l%MOD != (a*g+b)%MOD: print("   false cal:",g,l,"pred",(a*g+b)%MOD)

def inv_mod(x,m=MOD): return pow(x,-1,m)
# map logs
print("\nLogs mapping:")
ev=defaultdict(list)
for c,e,l in logs:
    a,b=clocks[c]
    g=(inv_mod(a)*(l-b))%MOD
    ev[e].append((c,g))
resolved={}; unresolved=[]
for e,lst in sorted(ev.items()):
    gs=[g for c,g in lst]
    cnt=Counter(gs).most_common()
    ok = len(cnt)==1
    inb = 1000<=gs[0]<=4000 if ok else False
    print(e, "n=",len(lst), "globals:",cnt[:4], "consistent",ok, "inb",inb)
    if ok: resolved[e]=gs[0]
    else: unresolved.append(e)
print("\nconsistent events:",len(resolved),"unresolved:",unresolved)
res_in=[(g,e) for e,g in resolved.items() if 1000<=g<=4000]
res_out=[(g,e) for e,g in resolved.items() if not (1000<=g<=4000)]
print("in-bounds events:",len(res_in),"out:",res_out)
res_in.sort()
print("sorted in-bounds:")
for g,e in res_in: print("  ",g,e)
ans=",".join(e for g,e in res_in)
print("ANSWER:",ans)
print("sha256:",hashlib.sha256(ans.encode()).hexdigest())
print("target:",j['answer_sha256'])
print("MATCH:", hashlib.sha256(ans.encode()).hexdigest()==j['answer_sha256'])
if hashlib.sha256(ans.encode()).hexdigest()==j['answer_sha256']:
    open('p28_clocks_ans.txt','w').write(ans)
