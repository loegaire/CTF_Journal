import json, collections
balj=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq15_balances.json'))
cl=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq15_clearing.json'))
mer=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq15_merchant.json'))
rates=cl['rates']; opening=balj['opening']; reported=balj['reported_close']
byterm=collections.defaultdict(list)
for c in cl['clock_calibration']: byterm[c['terminal']].append(c['raw']-c['trusted'])
off={t:collections.Counter(v).most_common(1)[0][0] for t,v in byterm.items()}
def dedup(lst):
    seen=set(); out=[]
    for r in lst:
        if r['id'] in seen: continue
        seen.add(r['id']); out.append(r)
    return out
credits=dedup(cl['credits']); events=dedup(mer['events']); refunds=dedup(mer['refunds'])
def conv(rate,amt):
    n,d=rates[rate]; return (2*n*amt+d)//(2*d)
gc=collections.defaultdict(list); gp=collections.defaultdict(list)
for c in credits: gc[(c['terminal'],c['auth'],c['rate'],c['settled_minor'])].append(c)
for e in events: gp[(e['terminal'],e['auth'],e['rate'],conv(e['rate'],e['minor']))].append(e)
match={}
for k in gp:
    pays=sorted(gp[k], key=lambda e:(e['time'],e['id']))
    creds=sorted(gc[k], key=lambda c:(c['raw_time']-off[c['terminal']],c['id']))
    assert len(pays)==len(creds)
    for p,c in zip(pays,creds):
        ct=c['raw_time']-off[c['terminal']]
        assert ct in (p['time'],p['time']+1)
        match[p['id']]=(p,c)
print("matched",len(match),"payments; unique events",len(events))
bal=dict(opening)
for p,c in match.values():
    bal[p['source']]-=p['minor']
    bal[c['destination']]+=c['settled_minor']
print("after payments")
# refunds
missing=0; rminor_same=0; rminor_diff=0
for r in refunds:
    pid=r['payment']
    if pid not in match:
        missing+=1; continue
    p,c=match[pid]
    if r['minor']==p['minor']: rminor_same+=1
    else: rminor_diff+=1
    bal[p['source']]+=r['minor']
    bal[c['destination']]-=conv(p['rate'], r['minor'])
print("refunds total",len(refunds),"missing payment refs",missing,"refund minor==payment minor",rminor_same,"diff",rminor_diff)
diffs={a:reported[a]-bal[a] for a in opening}
nz={a:v for a,v in diffs.items() if v!=0}
print("num nonzero diffs",len(nz))
for a in sorted(nz): print("  ",a,diffs[a],"reported",reported[a],"computed",bal[a])
ans=','.join(f"{a}:{diffs[a]}" for a in sorted(nz))
print("ANSWER:",ans)
open('/home/thinh/ctf/bypassctf/scratch/21/seq15_copper_answer.txt','w').write(ans)
