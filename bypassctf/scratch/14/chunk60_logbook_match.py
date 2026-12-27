import re,json,hashlib,bisect
from collections import Counter,defaultdict
h=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_060.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>',h,re.S)
obj=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])
d={e['name']:e['json'] for e in obj}
amb=d['amber.json']['fragments']; obs=d['obsidian.json']['fragments']; hd=d['headers.json']
headers=hd['headers']; cal=hd['clock_calibration']
off={}
for med in ['amber','obsidian']:
    off[med]=Counter(c['trusted']-c['raw'] for c in cal if c['medium']==med).most_common(1)[0][0]
print("offsets",off)
# sort fragments by corrected time
def prep(frs,o):
    arr=sorted((f['raw_time']+o,f['fragment']) for f in frs)
    ts=[a for a,b in arr]
    return arr,ts
A,At=prep(amb,off['amber']); O,Ot=prep(obs,off['obsidian'])
def near(arr,ts,t,win=2):
    i=bisect.bisect_left(ts,t-win); j=bisect.bisect_right(ts,t+win)
    return [arr[k][1] for k in range(i,j)]
valid=defaultdict(list)  # seq -> list of (header,payload)
zero=0; multi=0; tot=0
for hh in headers:
    t=hh['time']; ca=near(A,At,t); co=near(O,Ot,t)
    matches=[]
    for a in ca:
        for o in co:
            payload=a+o
            s=f"{hh['id']}|{hh['sequence']}|{hh['time']}|{payload}|{hh['parent']}"
            if hashlib.sha256(s.encode()).hexdigest()==hh['digest']:
                matches.append((a,o,payload))
    tot+=len(matches)
    if len(matches)==0: zero+=1
    elif len(matches)>1: multi+=1
    for a,o,p in matches:
        valid[hh['sequence']].append((hh,a,o,p))
print("headers",len(headers),"no payload match",zero,"multi",multi,"total matches",tot)
print("valid by seq",{k:len(v) for k,v in sorted(valid.items())})
print("seqs missing",[s for s in range(42) if s not in valid])
# show valid records by seq
for s in sorted(valid):
    for hh,a,o,p in valid[s]:
        print("SEQ",s,"id",hh['id'],"time",hh['time'],"parent",hh['parent'][:12],"digest",hh['digest'][:12],"payload",p)
# chain analysis
genesis=hd['genesis']; terminal=hd['terminal']
# build lookup of valid records by digest and seq
recs=[]
for s in valid:
    for hh,a,o,p in valid[s]:
        recs.append({'seq':s,'id':hh['id'],'time':hh['time'],'parent':hh['parent'],'digest':hh['digest'],'payload':p})
print("total valid records",len(recs))
# examine parent/digest links among valid
dig_set={r['digest'] for r in recs}
par_set={r['parent'] for r in recs}
print("valid digests also parent",len(dig_set&par_set),"terminal in valid digests",terminal in dig_set,"genesis parents",sum(1 for r in recs if r['parent']==genesis))
# check sequence 0 parent genesis
print("seq0 valid records",[ (r['id'],r['parent']==genesis,r['digest'][:10]) for r in recs if r['seq']==0])
# chain DFS from seq0 parent genesis to seq41 digest terminal
byseq=defaultdict(list)
for r in recs: byseq[r['seq']].append(r)
paths=[]
def dfs(seq,parent_digest,path):
    if seq==42:
        if path[-1]['digest']==terminal:
            paths.append(list(path))
        return
    for r in byseq.get(seq,[]):
        if r['parent']==parent_digest:
            # maybe prune if seq41 digest terminal required
            dfs(seq+1,r['digest'],path+[r])
dfs(0,genesis,[])
print("chains found",len(paths))
for path in paths:
    print("PATH len",len(path),"ids",','.join(r['id'] for r in path))
    # print payloads
    payloads=''.join(r['payload'] for r in path)
    print(" payload concat sha",hashlib.sha256(payloads.encode()).hexdigest())
    print(" first payload",path[0]['payload'],"last",path[-1]['payload'])
# also analyze reachability if no path
