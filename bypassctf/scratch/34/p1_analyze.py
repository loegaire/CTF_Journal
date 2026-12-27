import json, collections
r=json.load(open('/home/thinh/ctf/bypassctf/scratch/34/records/seq1_rec0.json'))
print(r['record']); print(r['specification']); print()
obs=r['observations'][0]['json']
print('keys',list(obs.keys()))
print('gain_options',obs['gain_options'],'bias_bounds',obs['bias_bounds'],'period_bounds',obs['step_period_bounds'],'bad_per_device',obs['bad_per_device'])
cal=obs['calibration']; ev=obs['events']
print('n calibration',len(cal),'n events',len(ev))
cnt=collections.Counter(c['device'] for c in cal)
print('cal per device',dict(sorted(cnt.items())))
ecnt=collections.Counter(e['device'] for e in ev)
print('events per device',dict(sorted(ecnt.items())))
# For each device, find (gain, period, bias) maximizing inliers
for dev in sorted(cnt):
    pts=[(c['reference'],c['raw']) for c in cal if c['device']==dev]
    best=[]
    for g in obs['gain_options']:
        for p in range(obs['step_period_bounds'][0], obs['step_period_bounds'][1]+1):
            resid=collections.Counter(raw - g*t - (t//p) for t,raw in pts)
            for b,n in resid.items():
                if obs['bias_bounds'][0] <= b <= obs['bias_bounds'][1]:
                    best.append((n,g,b,p))
    best.sort(reverse=True)
    print(dev,'npts',len(pts),'top fits',best[:5])
