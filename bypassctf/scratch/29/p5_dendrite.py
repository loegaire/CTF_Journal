import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json
from collections import Counter, defaultdict
from chainlib import parse_record
plain=open('chunk3_plain.bin','rb').read()
title,arts=parse_record(3,plain)
obs=arts[1]['obs'][0]['json']
leaves=obs['leaves']; reps=obs['replicates']
print("leaves", len(leaves), leaves[:5], "replicates", len(reps))
byp=defaultdict(list)
for a,b,v in reps:
    byp[(a,b)].append(v)
print("pairs", len(byp), "expected", len(leaves)*(len(leaves)-1)//2)
cnt=Counter(len(v) for v in byp.values()); print("reps per pair:", cnt)
# majority
bad=0
dist={}
modes=Counter()
for k,vs in byp.items():
    c=Counter(vs); mode,n=c.most_common(1)[0]
    modes[n]+=1
    if n!=5: bad+=1
    dist[k]=mode
print("mode multiplicity histogram:", modes, "pairs with mode!=5:", bad)
# some raw examples
for k in list(byp)[:3]: print(k, sorted(byp[k]))

# reconstruct ultrametric tree by union-find over pairs sorted by distance
pairs=[]
for i,a in enumerate(leaves):
    for b in leaves[i+1:]:
        key=(a,b) if (a,b) in dist else (b,a)
        pairs.append((dist[key], a, b))
pairs.sort()
parent={l:l for l in leaves}
members={l:[l] for l in leaves}
def find(x):
    while parent[x]!=x:
        parent[x]=parent[parent[x]]; x=parent[x]
    return x
merges=[]  # (height, sorted leaves)
heights=[]
for d,a,b in pairs:
    ra,rb=find(a),find(b)
    if ra!=rb:
        cl=members[ra]+members[rb]
        merges.append((d, sorted(cl)))
        heights.append(d)
        parent[ra]=rb
        members[rb]=cl
print("merges:", len(merges), "distinct heights:", len(set(heights)))
print("heights sorted? ", heights==sorted(heights), "unique?", len(set(heights))==len(heights))
ans=";".join(f"{h}:"+",".join(sorted(cl)) for h,cl in merges)
print("answer length", len(ans))
print(ans[:400])
open('p5_dendrite_ans.txt','w').write(ans)
# sanity: verify the tree distances reproduce all majority dists
# build leaf->cluster heights map via merges: for each pair, LCA height = smallest merge containing both
def lca_height(a,b):
    for h,cl in merges:
        if a in cl and b in cl: return h
ok=True
for (a,b),v in dist.items():
    if lca_height(a,b)!=v: ok=False; print("mismatch",a,b,v,lca_height(a,b)); break
print("ultrametric verified:", ok)
