import sys
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
from lib21 import *
recs,repairs=load_plf()
cl=cluster_seq(recs)
for seq in [0,2,15,23]:
    print("=== seq",seq)
    for ci,c in enumerate(sorted(cl[seq], key=lambda c: (min(x['med'] for x in c), min(x['loc'] for x in c)))):
        ms=sorted(x['med'] for x in c)
        print(f" cl{ci}: meds {ms} secs {[x['sec'] for x in c]} deltas {[x['delta'] for x in c]} reps {[x['rep'] for x in c]}")
        for x in c: print("     ", x['frag'].hex())
        if len(c)>1:
            print("      pair xor:", xor(c[0]['frag'],c[1]['frag']).hex(), "ham", ham(c[0]['frag'],c[1]['frag']))
            if len(c)>2: print("      xor01", xor(c[1]['frag'],c[2]['frag']).hex())
