import sys, numpy as np
from scipy.io import wavfile
from scipy import signal

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
t=np.arange(N)
LPcut = 30.0
b,a = signal.butter(4, LPcut/(sr/2))
P=np.zeros((8,N))
for j,f in enumerate(FREQS):
    z = sig*np.exp(-2j*np.pi*f*t/sr)
    z_lp = signal.filtfilt(b,a,z)
    P[j] = np.abs(z_lp)**2
li=np.argmax(P[:4],axis=0); hi=np.argmax(P[4:],axis=0)
cls=li*4+hi
# boundary detection: sample where cls changes; require sustained
changes=[]
i=100
while i < N-50:
    if cls[i+1]!=cls[i]:
        # check stability: class at i+40 equals cls[i+1]
        if np.all(cls[i+1:i+40]==cls[i+1]):
            changes.append(i+1); i+=50
        else: i+=1
    else: i+=1
print("changes:", len(changes))
print("first 50 changes:", changes[:50])
print("first 50 intervals:", np.diff(changes[:51]))
# decode each segment class at midpoint with power
print("\nsegments:")
for k in range(min(60,len(changes)-1)):
    a0,b0=changes[k], changes[k+1]
    mid=(a0+b0)//2
    lp=[int(np.argmax(P[:4,mid])), int(np.argmax(P[4:,mid]))]
    print(f"{k:3d} {a0:6d}..{b0:6d} dur={b0-a0:4d} class={cls[mid]:X} pair=({LOW[lp[0]]},{HIGH[lp[1]]}) conf={(np.max(P[:4,mid])+np.max(P[4:,mid]))/P[:,mid].sum():.2f}")
