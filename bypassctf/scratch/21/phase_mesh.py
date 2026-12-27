import json, collections
pm=json.load(open('/home/thinh/ctf/bypassctf/scratch/21/seq3_phase-mesh.json'))
p=pm['modulus']; anchor=pm['anchor']; nodes=pm['nodes']; readings=pm['readings']; nfaults=pm['faults']
delta={}
for r in readings:
    delta[(r['a'],r['b'])]=r['delta']
# initial: from anchor
phase={}
for u in nodes:
    if u==anchor[0]: phase[u]=anchor[1]
    elif (anchor[0],u) in delta: phase[u]=(anchor[1]+delta[(anchor[0],u)])%p
    elif (u,anchor[0]) in delta: phase[u]=(anchor[1]-delta[(u,anchor[0])])%p
print("initial known",len(phase))
def est_from(v,u):
    if v==u: return None
    if (v,u) in delta: return delta[(v,u)]
    if (u,v) in delta: return -delta[(u,v)]
    return None
for it in range(20):
    newphase={}
    for u in nodes:
        ests=[]
        for v in nodes:
            d=est_from(v,u)
            if d is not None: ests.append((phase[v]+d)%p)
        cnt=collections.Counter(ests)
        newphase[u]=cnt.most_common(1)[0][0]
    changed=sum(1 for u in nodes if newphase[u]!=phase[u])
    phase=newphase
    bad=sum(1 for r in readings if (phase[r['b']]-phase[r['a']])%p != r['delta'])
    print("iter",it,"changed",changed,"bad",bad,"expected",nfaults)
    if changed==0: break
# check anchor
print("anchor assumed",anchor[1],"got",phase[anchor[0]])
# anchor forces global shift; apply shift if needed
shift=(anchor[1]-phase[anchor[0]])%p
if shift: phase={k:(v+shift)%p for k,v in phase.items()}
bad=[r['id'] for r in readings if (phase[r['b']]-phase[r['a']])%p != r['delta']]
print("final bad count",len(bad),"faults",nfaults)
assert len(bad)==nfaults
ans=','.join(str(phase[n]) for n in nodes)+'|'+','.join(sorted(bad))
print("phases:",[phase[n] for n in nodes])
print("ANSWER:",ans[:500])
open('/home/thinh/ctf/bypassctf/scratch/21/seq3_phase_answer.txt','w').write(ans)
