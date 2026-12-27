# Pilot (value 256) may appear as the FIRST symbol of each page but my col0 decodes vary.
# Test: for each page, find WHICH of the 35 slots decodes to 256 most often:
import numpy as np
best=np.load("/home/thinh/ctf/bypassctf/scratch/agents/omp1/61_syms2.npy")
counts=[(best[:,c]==256).sum() for c in range(35)]
print("256 count per slot:", counts)
# maybe the pilot is transmitted BETWEEN pages (extra symbol not counted in spp=35)?
# Then total = 980*35 + 980 = 347900 symbols = 334: frames 334: no: 347900*96=33598400
# != 3292800. no.
# Check slot histogram of 256 across the audio for arbitrary offsets — find frames
# decoding to 256 anywhere:
idx256=np.where(best==256)
print("256 positions (page,slot):", list(zip(idx256[0][:20], idx256[1][:20])), "total", len(idx256[0]))
