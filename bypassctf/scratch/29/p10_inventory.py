import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, itertools
from collections import defaultdict
from chainlib import parse_record
plain=open('chunk6_plain.bin','rb').read()
title,arts=parse_record(6,plain)
obs=arts[0]['obs'][0]['json']
items=obs['items']; TM=obs['total_mass']; TF=obs['total_flux']; cc=obs['class_counts']
byclass=defaultdict(list)
for it in items: byclass[it['class']].append(it)
# choose subsets per class
def class_combos(c, k):
    out=[]
    for comb in itertools.combinations(byclass[c], k):
        out.append((sum(x['mass'] for x in comb), sum(x['flux'] for x in comb), tuple(x['id'] for x in comb)))
    return out
C0=class_combos(0,cc[0]); C1=class_combos(1,cc[1]); C2=class_combos(2,cc[2]); C3=class_combos(3,cc[3]); C4=class_combos(4,cc[4])
print("combo counts:", [len(x) for x in (C0,C1,C2,C3,C4)])
# MITM: left = C0 x C1 x C2, right = C3 x C4
left=[]
for a in C0:
    for b in C1:
        for c in C2:
            left.append((a[0]+b[0]+c[0], a[1]+b[1]+c[1], a[2]+b[2]+c[2]))
right=defaultdict(list)
for a in C3:
    for b in C4:
        right[(a[0]+b[0], a[1]+b[1])].append(a[2]+b[2])
print("left",len(left),"right",sum(len(v) for v in right.values()))
sols=[]
for m,f,ids in left:
    need=(TM-m, TF-f)
    if need in right:
        for ids2 in right[need]:
            sols.append(ids+ids2)
print("solutions:", len(sols))
for s in sols:
    ans=",".join(sorted(s))
    print("ANS:", ans)
    open('p10_inventory_ans.txt','w').write(ans)
