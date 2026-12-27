import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
win=80; hop=10
starts=np.arange(0, N-win, hop)
# precompute
w=np.hanning(win)
E=np.exp(-2j*np.pi*np.outer(FREQS, np.arange(win))/sr)  # 8xwin
# batch: build matrix of segments via stride tricks
from numpy.lib.stride_tricks import sliding_window_view
sw = sliding_window_view(sig, win)[::hop][:len(starts)]  # M x win
P = np.abs((sw*w) @ E.T)**2  # M x 8
li=np.argmax(P[:,:4],axis=1); hi=np.argmax(P[:,4:],axis=1)
cls=(li*4+hi)
conf=(np.max(P[:,:4],axis=1)+np.max(P[:,4:],axis=1))/(P.sum(axis=1)+1e-12)
valid = conf>0.6
# smooth: for each window, take majority class in +-3 windows
from collections import Counter
sm=[]
for i in range(len(cls)):
    lo=max(0,i-3); hi2=min(len(cls),i+4)
    c=Counter(cls[lo:hi2][valid[lo:hi2]])
    sm.append(c.most_common(1)[0][0] if c else -1)
sm=np.array(sm)
# runs
runs=[]
cur=sm[0]; st=0
for i in range(1,len(sm)):
    if sm[i]!=cur:
        runs.append((st, i, cur, starts[st], starts[i-1]+win))
        cur=sm[i]; st=i
runs.append((st,len(sm),cur,starts[st],starts[-1]+win))
# merge tiny runs (<3 windows) into neighbors
print("first 60 runs: idx_start..idx_end class sample_start..sample_end dur")
for r in runs[:60]:
    print(f"{r[0]:5d}..{r[1]:5d} cls={'--' if r[2]<0 else '%X'%r[2]:>2} samples {r[3]:6d}..{r[4]:6d} dur={r[4]-r[3]:5d}")
