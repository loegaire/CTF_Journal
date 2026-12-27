import json
from collections import defaultdict, Counter

bal=json.load(open('rec12_art0_0_balances.json'))
clr=json.load(open('rec12_art0_1_clearing.json'))
mer=json.load(open('rec12_art0_2_merchant.json'))
rates={k:tuple(v) for k,v in clr['rates'].items()}
opening=bal['opening']; reported=bal['reported_close']
accounts=sorted(opening)

def dedupe(lst):
    seen={}
    for r in lst:
        k=r['id']
        if k in seen:
            assert seen[k]==r, ("diff dup", k)
        seen[k]=r
    return list(seen.values())

credits=dedupe(clr['credits']); events=dedupe(mer['events']); refunds=dedupe(mer['refunds'])
print("dedup counts credits/events/refunds:",len(credits),len(events),len(refunds))

# majority offset per terminal
off_counts=defaultdict(Counter)
for c in clr['clock_calibration']:
    off_counts[c['terminal']][c['raw']-c['trusted']]+=1
offset={}
for t,ct in off_counts.items():
    (o,cnt),=ct.most_common(1)
    assert cnt==5
    offset[t]=o
print("offsets:",offset)

def conv(rate, amt):
    n,d=rates[rate]
    # round half up: floor((2*n*amt + d)/(2*d))
    return (2*n*amt + d)//(2*d)

# check conversion of all events
# group events and credits by (terminal, auth, rate, settled)
eg=defaultdict(list); cg=defaultdict(list)
for e in events:
    eg[(e['terminal'],e['auth'],e['rate'],conv(e['rate'],e['minor']))].append(e)
for c in credits:
    cg[(c['terminal'],c['auth'],c['rate'],c['settled_minor'])].append(c)
print("event groups",len(eg),"credit groups",len(cg))
print("group key diff:",len(set(eg)^set(cg)))
mism=[k for k in set(eg)|set(cg) if len(eg[k])!=len(cg[k])]
print("groups with unequal size:",len(mism))
for k in mism[:10]: print("  ",k,"events",len(eg[k]),"credits",len(cg[k]))

match={}  # event id -> credit
bad_time=0; tdiffs=Counter()
for k in cg:
    es=sorted(eg[k], key=lambda e:(e['time'], e['id']))
    cs=sorted(cg[k], key=lambda c:(c['raw_time']-offset[c['terminal']], c['id']))
    if len(es)!=len(cs): continue
    for e,c in zip(es,cs):
        ct=c['raw_time']-offset[c['terminal']]
        d=ct-e['time']
        tdiffs[d]+=1
        if not (d in (0,1)):
            bad_time+=1
            if bad_time<=10: print("  BADTIME",e['id'],e['time'],"->",c['id'],ct,"d",d,k)
        match[e['id']]=c
print("time diffs:",tdiffs,"bad_time",bad_time)
print("matched",len(match),"of",len(events))

# compute balances
cred_amt=defaultdict(int); deb_amt=defaultdict(int)
for e in events:
    c=match.get(e['id'])
    if c is None: continue
    deb_amt[e['source']]+=e['minor']
    cred_amt[c['destination']]+=c['settled_minor']
# refunds
missing=0
for r in refunds:
    e=next_e=events_by_id=None
    if r['payment'] not in {e['id'] for e in events[:0]}:
        pass
# build dict
ev_by={e['id']:e for e in events}
for r in refunds:
    e=ev_by.get(r['payment'])
    if e is None:
        missing+=1; continue
    c=match[e['id']]
    src=e['source']; dst=c['destination']
    amt=r['minor']
    cred_amt[src]+=amt
    deb_amt[dst]+=conv(e['rate'], amt)
print("refunds missing payment:",missing)
computed={a: opening[a]+cred_amt[a]-deb_amt[a] for a in accounts}
diffs={a: reported[a]-computed[a] for a in accounts if reported[a]!=computed[a]}
print("num differing accounts:",len(diffs))
for a in sorted(diffs): print(" ",a,"reported",reported[a],"computed",computed[a],"diff",diffs[a])
ans=",".join(f"{a}:{diffs[a]}" for a in sorted(diffs))
print("ANSWER:",ans)
if len(diffs)==11:
    open('p24_ledger_ans.txt','w').write(ans)
