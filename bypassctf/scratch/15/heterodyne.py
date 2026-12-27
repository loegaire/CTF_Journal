import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64)
N = len(sig)
t = np.arange(N)
LOW = [697,770,852,941]; HIGH=[1209,1336,1477,1633]
freqs = np.array(LOW+HIGH)*8000/8200

W = 60
P = []
for f in freqs:
    z = sig * np.exp(-2j*np.pi*f*t/sr)
    c = np.cumsum(np.concatenate([[0], z]))
    env = (c[W:] - c[:-W]) / W  # length N-W+1, centered at i+W/2
    env = np.concatenate([np.zeros(W//2), env, np.zeros(W-W//2)])[:N]
    P.append(np.abs(env)**2)
P = np.array(P)
li = np.argmax(P[:4], axis=0); hi = np.argmax(P[4:], axis=0)
cls = li*4+hi
tot = P.sum(axis=0); conf = (np.max(P[:4],axis=0)+np.max(P[4:],axis=0))/(tot+1e-12)
# smooth class via majority? Just find change points where cls changes and stays for >=50 samples
changes = []
i = 0
while i < N-1:
    if cls[i+1] != cls[i]:
        # find next stable region
        changes.append(i+1)
        i += 50
    else:
        i += 1
print("raw changes:", len(changes))
print("first 40 changes:", changes[:40])
if len(changes) > 1:
    d = np.diff(changes)
    print("first 40 intervals:", d[:40])
    print("median interval:", np.median(d), "mean:", np.mean(d))
# find transitions where confidence is low around change
# print detail around first few transitions
for c in changes[:8]:
    print(f"change at {c}: cls left {cls[c-30]:X} right {cls[c+30]:X} conf {conf[c]:.2f}")
