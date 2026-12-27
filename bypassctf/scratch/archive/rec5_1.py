import json, hashlib
d=json.load(open('scratch/archive/folio05.json'))
c=d['cryptograms'][1]; o=c['observations'][0]['json']
probes=o['probes']; target=o['target']; want=o['answer_sha256']
print('probes',len(probes),'target',len(target),'sha',want)
# probes columns input, p^k(input), p^(k+1)(input)
a_to_b={}
ok=True
for x,a,b in probes:
    if a in a_to_b and a_to_b[a]!=b: ok=False
    a_to_b[a]=b
print('consistent',ok,'domain size',len(a_to_b),'range size',len(set(a_to_b.values())))
# check single cycle
start=0; cur=start; seen=[]
for _ in range(43):
    seen.append(cur); cur=a_to_b.get(cur)
print('cycle len',len(set(seen)),'returned',cur)
pre={b:a for a,b in a_to_b.items()}
ans=','.join(str(pre[t]) for t in target)
print('ANSWER',ans)
print('sha',hashlib.sha256(ans.encode()).hexdigest(),'want',want)
open('scratch/archive/rec5_1_answer.txt','w').write(ans)
