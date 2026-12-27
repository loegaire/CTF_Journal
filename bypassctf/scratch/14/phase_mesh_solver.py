import re, json
from collections import Counter, defaultdict

html=open('/home/thinh/ctf/bypassctf/scratch/14/chunk_026.html',encoding='utf-8').read()
arts=re.findall(r'<article>(.*?)</article>', html, re.S)
j=json.loads(re.findall(r'<script type="application/json">(.*?)</script>',arts[0],re.S)[0])[0]['json']
P=j['modulus']; nodes=j['nodes']; readings=j['readings']; faults=j['faults']
anchor_name,anchor_phase=j['anchor']
idx={nm:i for i,nm in enumerate(nodes)}
n=len(nodes)
# edge arrays: delta[(u,v)] = phase[v]-phase[u] mod P; store for directed both ways
d={(u,v):None for u in range(n) for v in range(n) if u!=v}
rid={}
for r in readings:
    a=idx[r['a']]; b=idx[r['b']]; dl=r['delta']%P
    d[(a,b)]=dl; d[(b,a)]=(-dl)%P
    rid[(a,b)]=r['id']; rid[(b,a)]=r['id']
# check complete
assert all(d[(u,v)] is not None for u in range(n) for v in range(n) if u!=v)
an=idx[anchor_name]
# initial estimates from direct anchor edges
x=[None]*n; x[an]=anchor_phase%P
for v in range(n):
    if v!=an: x[v]=(x[an]+d[(an,v)])%P
# iterative mode voting
for it in range(20):
    newx=x[:]
    changed=0
    for v in range(n):
        if v==an: continue
        votes=Counter((x[u]+d[(u,v)])%P for u in range(n) if u!=v)
        val,cnt=votes.most_common(1)[0]
        # print top counts on first iterations
        if val!=x[v]: changed+=1
        newx[v]=val
    x=newx
    print("iter",it,"changed",changed)
    if changed==0: break
# counts
mismatch=[]
for r in readings:
    a=idx[r['a']]; b=idx[r['b']]
    if (x[b]-x[a])%P != r['delta']%P: mismatch.append(r['id'])
print("anchor",x[an],"expected",anchor_phase)
print("mismatches",len(mismatch),"faults",faults)
print("mismatch ids sorted",sorted(mismatch)[:20],"...")
# check vote margins for each node under final x
margins=[]
for v in range(n):
    if v==an: continue
    votes=Counter((x[u]+d[(u,v)])%P for u in range(n) if u!=v)
    val,cnt=votes.most_common(1)[0]
    second=votes.most_common(2)[1][1] if len(votes)>1 else 0
    margins.append((cnt,second,v,val))
margins.sort()
print("weakest margins (top,second,node,val):",margins[:10])
ans=','.join(str(x[i]) for i in range(n))+'|'+','.join(sorted(mismatch))
print("answer len",len(ans))
print(ans)
open('phase_answer.txt','w').write(ans)
open('phase_fault_ids.txt','w').write(','.join(sorted(mismatch)))
