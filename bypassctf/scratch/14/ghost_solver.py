import re, json, numpy as np, random
from collections import Counter

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_031.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js0=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={it['name']:it['json'] for it in js0}
cal=d['calibration.json']; Arows=d['instrument-a.json']['rows']; Brows=d['instrument-b.json']['rows']
A_bad=d['instrument-a.json']['bad_count']; B_bad=d['instrument-b.json']['bad_count']
p=[0,6,5,7,2,3,1,4]; gain=3; bias=24; q=cal['quantum']
X=np.array([[1]+r['features'] for r in Arows],dtype=np.float64)
y=np.array([r['reading'] for r in Arows],dtype=np.float64)
n=len(Arows)
rng=random.Random(12345)
models=Counter()
for it in range(30000):
    idx=rng.sample(range(n),9)
    M=X[idx]; b=y[idx]
    try:
        sol=np.linalg.solve(M,b)
    except np.linalg.LinAlgError:
        continue
    csol=np.rint(sol)
    if np.max(np.abs(sol-csol))>1e-4: continue
    c=tuple(int(v) for v in csol)
    if any(abs(v)>1000 for v in c): continue
    pred=X@np.array(c,dtype=np.float64)
    cnt=int(np.sum(pred==y))
    if cnt>=20:
        models[c]+=1
print("distinct models found (cnt matches: #hits):")
res=[]
for c,hits in models.items():
    pred=X@np.array(c)
    cnt=int(np.sum(pred==y))
    inb=all(-27<=v<=27 for v in c)
    res.append((cnt,inb,c,hits))
res.sort(key=lambda z:(-z[0],z[2]))
for cnt,inb,c,hits in res:
    print("A match",cnt,"within[-27,27]",inb,"hits",hits,"coeffs",c)
# If no model with count 23 found because float issues, or too many: report count distribution
print("total distinct",len(models))
