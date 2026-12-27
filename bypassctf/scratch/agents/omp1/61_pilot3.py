# Maybe the pilot is 256 FRAMES of a fixed tone BEFORE the 35 symbols per page:
# page = 256 frames pilot + 35*96 symbol frames? Per page = 256+3360=3616 frames.
# 980 pages = 3543680 > audio after any offset... total audio 5301360.
# Data region = last 34300*96=3292800. If pages need 3616 frames each: 980*3616=3543680
# > 3292800 => page_count must be less: (3292800-256)/3616 = 910.6. Hmm.
# ALTERNATIVE: 'pilot': 256 = the pilot SYMBOL value=256; 'symbols_per_page': 35 = pilot
# + low + high + 32 obs. My decode says col0 isn't constant 256 — maybe my frequency
# model for symbol 256 is wrong: symbol<=256 means symbol=256 occurs with a=15,b=1?
# 17*15+1=256 yes. But maybe a=15,b=17 => 272>256 excluded; so (15,1).
# OR the pilot uses a=15,b=... the formula z[n]=A exp(i phi[n]) with A=1550 observed.
# Maybe the pilot tone is DIFFERENT: e.g., pure 700Hz (a=0,b=0 => symbol 0)?
# Test: distribution of col0 across all 980 pages from the full decode:
import numpy as np
best=np.load("/home/thinh/ctf/bypassctf/scratch/agents/omp1/61_syms2.npy")
vals,counts=np.unique(best[:,0],return_counts=True)
top=sorted(zip(counts,vals),reverse=True)[:8]
print("col0 distribution top:", top)
# also col1, col2
for c in (1,2):
    vals,counts=np.unique(best[:,c],return_counts=True)
    print(f"col{c} top:", sorted(zip(counts,vals),reverse=True)[:5])
