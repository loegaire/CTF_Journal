import json, collections, hashlib
r=json.load(open('/home/thinh/ctf/bypassctf/scratch/34/records/seq1_rec0.json'))
obs=r['observations'][0]['json']
cal=obs['calibration']; ev=obs['events']
params={}
for dev in sorted(set(c['device'] for c in cal)):
    pts=[(c['reference'],c['raw']) for c in cal if c['device']==dev]
    best=None
    for g in obs['gain_options']:
        for p in range(obs['step_period_bounds'][0], obs['step_period_bounds'][1]+1):
            resid=collections.Counter(raw - g*t - (t//p) for t,raw in pts)
            for b,n in resid.items():
                if obs['bias_bounds'][0] <= b <= obs['bias_bounds'][1]:
                    cand=(n,g,b,p)
                    if best is None or cand>best: best=cand
    params[dev]=best
print('params',params)
# invert
def invert(dev,raw):
    n,g,b,p=params[dev]
    x=raw-b
    sols=[]
    for t in range(max(0,x//(g+1)-5), x//g+6):
        if g*t + (t//p) == x: sols.append(t)
    return sols
evs=[]
for e in ev:
    sols=invert(e['device'], e['raw'])
    if len(sols)!=1:
        print('AMBIG/MISS',e,sols)
    evs.append((sols[0] if sols else None, e['id'], e['device'], e['raw'], sols))
evs.sort()
ts=[x[0] for x in evs]
print('all unique t?',len(set(ts))==len(ts), 'n',len(evs))
ids=','.join(e[1] for e in evs)
calib=';'.join('%s:%d,%d,%d'%(d,params[d][1],params[d][2],params[d][3]) for d in sorted(params))
ans=ids+'|'+calib
print('ANSWER1:',ans)
print('len',len(ans),'sha256',hashlib.sha256(ans.encode()).hexdigest())
