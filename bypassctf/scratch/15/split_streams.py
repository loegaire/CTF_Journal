import sys, numpy as np
from scipy.io import wavfile
from scipy import signal

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
t=np.arange(N)
b,a=signal.butter(4, 25/(sr/2))
P=np.zeros((8,N))
for j,f in enumerate(FREQS):
    z=sig*np.exp(-2j*np.pi*f*t/sr)
    P[j]=np.abs(signal.filtfilt(b,a,z))**2

def runs_of(mask_idx, base):
    changes=[]; i=100
    while i<N-40:
        if mask_idx[i+1]!=mask_idx[i] and np.all(mask_idx[i+1:i+30]==mask_idx[i+1]):
            changes.append(i+1); i+=40
        else: i+=1
    out=[]
    for k in range(len(changes)-1):
        a0,b0=changes[k],changes[k+1]
        mid=(a0+b0)//2
        out.append((a0,b0,b0-a0, base+int(mask_idx[mid])))
    return out

for name, sl in [("LOW", slice(0,4)), ("HIGH", slice(4,8))]:
    idx = np.argmax(P[sl], axis=0)
    rs = runs_of(idx, 0 if name=="LOW" else 4)
    print(f"=== {name} stream, {len(rs)} runs ===")
    print("first 40 runs:")
    for r in rs[:40]:
        freq = (LOW if name=="LOW" else HIGH)[r[3]-(0 if name=="LOW" else 4)]
        print(f"  {r[0]:6d}..{r[1]:6d} dur={r[2]:4d} f={freq}")
