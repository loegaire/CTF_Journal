import re, json, itertools
from collections import Counter, defaultdict
from fractions import Fraction

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_024.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
js0=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={it['name']:it['json'] for it in js0}
cp=d['control-points.json']; sv=d['surveys.json']
ties=cp['ties']; scales=cp['scales']; vpf=cp['valid_per_frame']
sperms=[(p,sg) for p in [(0,1),(1,0)] for sg in itertools.product([1,-1],repeat=2)]
def apply_sp(l,p,sg): return tuple(sg[i]*l[p[i]] for i in range(2))
byframe=defaultdict(list)
for t in ties: byframe[t['frame']].append(t)
known={}; badctl=[]
for f in sorted(byframe):
    best=[]
    for s in scales:
        for p,sg in sperms:
            offs=Counter()
            for t in byframe[f]:
                v=apply_sp(t['local'],p,sg); offs[tuple(t['global'][i]-s*v[i] for i in range(2))]+=1
            for off,cnt in offs.items():
                if cnt>=vpf: best.append((cnt,s,p,sg,off))
    best.sort(key=lambda z:-z[0])
    cnt,s,p,sg,off=best[0]; known[f]=(s,p,sg,off)
    for t in byframe[f]:
        v=apply_sp(t['local'],p,sg); g=tuple(s*v[i]+off[i] for i in range(2))
        if list(g)!=t['global']: badctl.append(t['id'])
badctl=sorted(badctl)
print("badctl",len(badctl),badctl)

stations=sv['stations']; limit=sv['limit']; valid=sv['valid_ranges']
G=[]
for st in stations:
    s,p,sg,off=known[st['frame']]; v=apply_sp(st['local'],p,sg); G.append(tuple(s*v[i]+off[i] for i in range(2)))
print("station frames per id", [(st['id'],st['frame'],G[i],st['square_range']) for i,st in enumerate(stations[:5])])
# precompute equations
E=[]
for i,(st,g) in enumerate(zip(stations,G)):
    r=st['square_range']; E.append((-2*g[0],-2*g[1],r-(g[0]*g[0]+g[1]*g[1])))
n=len(stations)
cands=defdict=defaultdict(list) if False else defaultdict(list)
import time
t0=time.time(); ntr=0
for i in range(n):
    a1,b1,d1=E[i]
    for j in range(i+1,n):
        a2,b2,d2=E[j]
        for k in range(j+1,n):
            a3,b3,d3=E[k]
            det=a1*(b2-b3)-b1*(a2-a3)+(a2*b3-b2*a3)
            if det==0: continue
            nbx=d1*(b2-b3)-b1*(d2-d3)+(d2*b3-b2*d3)
            nby=a1*(d2-d3)-d1*(a2-a3)+(a2*d3-d2*a3)
            nC=a1*(b2*d3-d2*b3)-b1*(a2*d3-d2*a3)+d1*(a2*b3-b2*a3)
            if nbx%det or nby%det or nC%det: continue
            bx=nbx//det; by=nby//det; C=nC//det
            if not (-limit<=bx<=limit and -limit<=by<=limit): continue
            if C != bx*bx+by*by: continue
            cands[(bx,by)].append((i,j,k)); ntr+=1
print("valid triple solves",ntr,"unique candidates",len(cands),"time",time.time()-t0)
# count matches for candidates
res=[]
for b,tr in cands.items():
    m=[]
    for idx,(st,g) in enumerate(zip(stations,G)):
        if (g[0]-b[0])**2+(g[1]-b[1])**2==st['square_range']: m.append(st['id'])
    res.append((len(m),b,m,len(tr)))
res.sort(key=lambda z:(-z[0],z[1]))
print("top candidates by match count:")
for cnt,b,m,tr in res[:20]:
    print(" matches",cnt,"beacon",b,"triplehits",tr,"ids",sorted(m)[:25])
# also candidates with exactly valid matches
exact=[x for x in res if x[0]==valid]
print("n candidates with exactly valid matches",len(exact))
for cnt,b,m,tr in exact[:10]: print("  EXACT",b,"matches",cnt,"ids",sorted(m))
