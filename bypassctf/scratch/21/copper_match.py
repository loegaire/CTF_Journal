import json, collections
bal=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq15_balances.json'))
cl=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq15_clearing.json'))
mer=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq15_merchant.json'))
rates=cl['rates']
# offsets
byterm=collections.defaultdict(list)
for c in cl['clock_calibration']: byterm[c['terminal']].append(c['raw']-c['trusted'])
off={t:collections.Counter(v).most_common(1)[0][0] for t,v in byterm.items()}
print("offsets",off)
def dedup(lst):
    seen=set(); out=[]
    for r in lst:
        if r['id'] in seen: continue
        seen.add(r['id']); out.append(r)
    return out
credits=dedup(cl['credits']); events=dedup(mer['events']); refunds=dedup(mer['refunds'])
print("dedup counts",len(credits),len(events),len(refunds))
def conv(rate,amt):
    n,d=rates[rate]
    return (2*n*amt + d)//(2*d)  # round half up
# group credits by (term,auth,rate,settled)
gc=collections.defaultdict(list)
for c in credits: gc[(c['terminal'],c['auth'],c['rate'],c['settled_minor'])].append(c)
gp=collections.defaultdict(list)
for e in events:
    amt=conv(e['rate'],e['minor'])
    gp[(e['terminal'],e['auth'],e['rate'],amt)].append(e)
print("credit groups",len(gc),"payment groups",len(gp))
# compare group sizes
ks=set(gc)|set(gp)
mismatch=[k for k in ks if len(gc.get(k,[]))!=len(gp.get(k,[]))]
print("groups with size mismatch:",len(mismatch))
if mismatch:
    for k in mismatch[:10]: print("  ",k,"credits",len(gc.get(k,[])),"pays",len(gp.get(k,[])))
# pair sequentially
matches={}; badtime=0; examples=[]
for k in gp:
    pays=sorted(gp[k], key=lambda e:(e['time'],e['id']))
    creds=sorted(gc.get(k,[]), key=lambda c:((c['raw_time']-off[c['terminal']]),c['id']))
    if len(pays)!=len(creds): continue
    for p,c in zip(pays,creds):
        ct=c['raw_time']-off[c['terminal']]
        if ct not in (p['time'], p['time']+1):
            badtime+=1
            if len(examples)<10: examples.append((p,c,ct))
        matches[p['id']]=(c,p)
print("pairs",len(matches),"badtime",badtime,examples[:5])
