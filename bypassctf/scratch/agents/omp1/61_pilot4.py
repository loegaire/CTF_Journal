# The pilot symbol may be 'pilot': 256 meaning 256 REPEATS?? Or pilot is a symbol with
# a=0,b=0 (700Hz)? Test: maybe my segment start is right but page boundaries drift:
# if each page = pilot(96) + 34 symbols... no, spp=35 given.
# Try treating the FIRST symbol of each page as unknown pilot; decode low/high from cols
# 1,2 and see if page indices form a consistent 0..979 sequence under SOME ordering:
import numpy as np
best=np.load("/home/thinh/ctf/bypassctf/scratch/agents/omp1/61_syms2.npy")
low=best[:,1].astype(int); high=best[:,2].astype(int)
# hypothesis: page_index = low + 257*high (radix 257); valid iff high<4 mostly
pi=low+257*high
import collections
vals=collections.Counter(pi)
# how many pi in 0..979?
inr=sum(1 for v in pi if 0<=v<980)
print("page indices in range:", inr, "/980; unique:", len(set(v for v in pi if 0<=v<980)))
# alternative: index = low*257+high? or high*257+low:
pi2=high+257*low
inr2=sum(1 for v in pi2 if 0<=v<980)
print("alt in range:", inr2, "unique:", len(set(v for v in pi2 if 0<=v<980)))
# Distribution of high values:
print("high counts:", collections.Counter(high).most_common(8))
print("low>256?:", (low>256).sum())
