import sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *

recs,repairs=load_plf()
print("total plf recs", len(recs), "repairs", len(repairs))
for r in repairs: print(" repaired sec",r[0],"byteoff",r[1],"-> med",r[2],"loc",r[3],"seq,delta",r[4])
cl=cluster_seq(recs)
print("seqs", len(cl))
for seq in sorted(cl):
    cls=cl[seq]
    # how many clusters per medium
    bymed=collections.Counter()
    sizes=[]
    for c in cls:
        meds=set(x['med'] for x in c)
        sizes.append(len(c))
        for m in meds: bymed[m]+=1
    print(f"seq {seq:2d}: nrec {sum(len(c) for c in cls):2d} nclust {len(cls):2d} sizes {sorted(sizes)} bymed {dict(bymed)}")
