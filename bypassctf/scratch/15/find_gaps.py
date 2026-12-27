import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
win=64; hop=16
from numpy.lib.stride_tricks import sliding_window_view
sw = sliding_window_view(sig, win)[::hop]
rms = np.sqrt(np.mean(sw**2, axis=1))
pos = np.arange(len(rms))*hop
print("rms percentiles:", np.percentile(rms,[0,1,2,5,10,25,50,75,90,99,100]))
thr = 2200
low = rms < thr
# intervals
ints=[]; i=0
while i<len(low):
    if low[i]:
        k=i
        while k<len(low) and low[k]: k+=1
        s,e = pos[i], pos[k-1]+win
        if e-s >= 32: ints.append((int(s),int(e),int(e-s), float(rms[i:k].mean())))
        i=k
    else: i+=1
print(f"low-rms intervals (<{thr}): {len(ints)}")
for s,e,d,m in ints[:80]:
    print(f"  [{s:7d}..{e:7d}] len={d:5d} meanrms={m:7.0f}")
