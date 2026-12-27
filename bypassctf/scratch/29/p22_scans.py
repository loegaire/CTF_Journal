import json, itertools
from collections import Counter

j=json.load(open('rec11_art1_obs0.json'))
G=[tuple(p) for p in j['global']]
Gset=set(G)
assert len(Gset)==65
K=j['matching_points']
perms=list(itertools.permutations(range(3)))
signed=[(p,sg) for p in perms for sg in itertools.product([1,-1],repeat=3)]
def applyP(p,sg,v): return [sg[i]*v[p[i]] for i in range(3)]

out={}
for sc in sorted(j['scans'], key=lambda s:s['id']):
    sid=sc['id']; pts=[tuple(p) for p in sc['points']]
    best=[]
    for p,sg in signed:
        mapped=[applyP(p,sg,v) for v in pts]
        cnt=Counter()
        for q in mapped:
            for g in G:
                cnt[(g[0]-q[0],g[1]-q[1],g[2]-q[2])]+=1
        for T,c in cnt.items():
            if c>=15:
                # verify
                ins=sum(1 for q in mapped if (q[0]+T[0],q[1]+T[1],q[2]+T[2]) in Gset)
                best.append((ins,c,p,sg,T))
    best.sort(key=lambda x:(-x[0],-x[1]))
    print(sid,"top candidates:",best[:5])
    # unique transform expecting ins=K
    good=[b for b in best if b[0]==K]
    # dedupe
    uniq={ (b[2],b[3],b[4]) for b in good }
    print("  good count",len(good),"unique",len(uniq))
    for b in sorted(uniq): print("   ",b)
    # pick top
    b=best[0]
    out[sid]={'p':b[2],'sg':b[3],'T':b[4],'matched':b[0]}
print(json.dumps(out, indent=1))
json.dump(out, open('p22_scans_transforms.json','w'))
# format answer
parts=[]
for sid in sorted(out):
    o=out[sid]
    vals=[str(x) for x in o['p']]+[str(x) for x in o['sg']]+[str(x) for x in o['T']]
    parts.append(sid+":"+",".join(vals))
ans=";".join(parts)
print("ANSWER:",ans)
open('p22_scans_ans.txt','w').write(ans)
