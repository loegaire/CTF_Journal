import json, hashlib, collections
d=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq11_observations.json'))
probes=d['probes']; target=d['target']; tsha=d['answer_sha256']
print("nprobes",len(probes),"ntarget",len(target),"sha",tsha)
tab=collections.defaultdict(dict)  # state -> input -> (out,nextstate)
for st,inp,out,ns in probes:
    tab[st][inp]=(out,ns)
states=sorted(tab); print("states",states,"inputs per state",{s:sorted(tab[s]) for s in states})
for s in states:
    outs=[tab[s][i][0] for i in sorted(tab[s])]
    print("state",s,"outputs",outs,"bijection",len(set(outs))==len(outs))
# decode
state=0; inputs=[]; ok=True
for t in target:
    cand=[i for i in sorted(tab[state]) if tab[state][i][0]==t]
    if len(cand)!=1: print("ambiguous/fail at",t,"state",state,"cand",cand); ok=False; break
    i=cand[0]; inputs.append(str(i)); state=tab[state][i][1]
print("ok",ok,"state after",state)
ans=''.join(inputs)
print("ANSWER len",len(ans)); print(ans)
print("sha",hashlib.sha256(ans.encode()).hexdigest(),"match",hashlib.sha256(ans.encode()).hexdigest()==tsha)
open('/home/thinh/ctf/bypassctf/scratch/21/seq11_statebus_answer.txt','w').write(ans)
