import re, json, itertools
from collections import Counter

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_028.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
c=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[1],re.S)[0])[0]['json']
glob=c['global']; scans=c['scans']; target=c.get('matching_points')
print("matching_points field",target,"nscans",len(scans))
perms=list(itertools.permutations(range(3)))
signs=list(itertools.product([1,-1],repeat=3))
signed=[(p,sg) for p in perms for sg in signs]
results={}
for sc in scans:
    pts=sc['points']; best=[]
    for p,sg in signed:
        cnt=Counter()
        for l in pts:
            v=tuple(sg[i]*l[p[i]] for i in range(3))
            for g in glob:
                t=(g[0]-v[0],g[1]-v[1],g[2]-v[2])
                cnt[t]+=1
        for t,ct in cnt.items():
            # ignore translation extremes? none
            if ct>=10: best.append((ct,p,sg,t))
    best.sort(key=lambda z:-z[0])
    print("scan",sc['id'],"top candidates:",best[:10])
    ct,p,sg,t=best[0]
    results[sc['id']]=(ct,p,sg,t)
# construct answer
parts=[]
for sid in sorted(results):
    ct,p,sg,t=results[sid]
    nums=list(p)+list(sg)+list(t)
    parts.append(f"{sid}:"+",".join(map(str,nums)))
ans=';'.join(parts)
print("ANSWER:",ans)
# count total matches == 21?
print("counts",{k:v[0] for k,v in results.items()})
open('clouds_answer.txt','w').write(ans)
