import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, hashlib, random
from collections import defaultdict, Counter
from chainlib import unseal, parse_record
plain = unseal(1, b'DISPATCH-BAB24261FF450D5F0081B4FD9ED84EE549AB4F0EDC23AD2F')
title, arts = parse_record(1, plain)
obs = arts[1]['obs'][0]['json']
cons = [tuple(c) for c in obs['constraints']]
print("constraints:", len(cons), "sha target:", obs['answer_sha256'])
nodes = sorted(set(x for a,b,o in cons for x in (a,b)))
print("nodes:", len(nodes), nodes)
# parallel edges
par = defaultdict(list)
for a,b,o in cons:
    par[(min(a,b),max(a,b))].append((a,b,o))
multi = {k:v for k,v in par.items() if len(v)>1}
print("parallel pairs:", len(multi))
for k,v in list(multi.items())[:15]: print("  ",k,v)
# inconsistent duplicates?
baddup = {k:v for k,v in multi.items() if len(set(oo for _,_,oo in v))>1}
print("conflicting parallel:", baddup)
