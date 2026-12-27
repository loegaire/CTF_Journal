import json, hashlib
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq5_observations.json'))
probes=d['probes']; target=d['target']; tsha=d['answer_sha256']
print("nprobes",len(probes),"ntarget",len(target),"sha",tsha)
p={}
for x,u,v in probes:
    p[u]=v
print("p size",len(p),"u set",len(set(u for _,u,_ in probes)),"v set",len(set(v for _,_,v in probes)))
# check single cycle
cur=0; seen=[]; 
while cur not in seen:
    seen.append(cur); cur=p[cur]
print("cycle len",len(seen),"covers all",len(seen)==43)
pre=[None]*(max(target)+1)
inv={v:k for k,v in p.items()}
ans=[]
for y in target:
    ans.append(inv[y])
s=','.join(map(str,ans))
print("answer:",s)
print("sha",hashlib.sha256(s.encode()).hexdigest(),"match",hashlib.sha256(s.encode()).hexdigest()==tsha)
open('/home/thinh/ctf/bypassctf/scratch/21/seq5_adjacent_answer.txt','w').write(s)
