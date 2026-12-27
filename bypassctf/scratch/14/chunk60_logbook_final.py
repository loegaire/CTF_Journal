import re,json,hashlib,bisect
from collections import Counter,defaultdict
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_060.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={e['name']:e['json'] for e in obj}
amb=d['amber.json']['fragments']; obs=d['obsidian.json']['fragments']; hd=d['headers.json']
headers=hd['headers']; cal=hd['clock_calibration']
off={med:Counter(c['trusted']-c['raw'] for c in cal if c['medium']==med).most_common(1)[0][0] for med in ['amber','obsidian']}
A=sorted((f['raw_time']+off['amber'],f['fragment']) for f in amb); At=[x[0] for x in A]
O=sorted((f['raw_time']+off['obsidian'],f['fragment']) for f in obs); Ot=[x[0] for x in O]
def near(arr,ts,t):
    i=bisect.bisect_left(ts,t-2); j=bisect.bisect_right(ts,t+2); return [arr[k][1] for k in range(i,j)]
# dedupe valid records by (seq,id,time,parent,digest,payload)
valid=set()
for hh in headers:
    for a in near(A,At,hh['time']):
        for o in near(O,Ot,hh['time']):
            payload=a+o
            s=f"{hh['id']}|{hh['sequence']}|{hh['time']}|{payload}|{hh['parent']}"
            if hashlib.sha256(s.encode()).hexdigest()==hh['digest']:
                valid.add((hh['sequence'],hh['id'],hh['time'],hh['parent'],hh['digest'],payload))
byseq=defaultdict(list)
for r in valid: byseq[r[0]].append(r)
genesis=hd['genesis']; terminal=hd['terminal']
paths=[]
def dfs(seq,parent,path):
    if seq==42:
        if path[-1][4]==terminal: paths.append(tuple(path))
        return
    for r in byseq.get(seq,[]):
        if r[3]==parent: dfs(seq+1,r[4],path+[r])
dfs(0,genesis,[])
uniq=set(paths)
print("unique paths",len(uniq))
assert len(uniq)==1
path=list(next(iter(uniq)))
print("len",len(path))
ids=[r[1] for r in path]
payloads=''.join(r[5] for r in path)
sha=hashlib.sha256(payloads.encode()).hexdigest()
ans=','.join(ids)+'|'+sha
print("IDS",','.join(ids))
print("SHA",sha,"payload total len",len(payloads))
open('logbook60_answer.txt','w').write(ans)
print("saved logbook60_answer.txt len",len(ans))
