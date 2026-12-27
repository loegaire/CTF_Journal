#!/usr/bin/env python3
"""56: classify each burst by which file-pair shares the noise copy."""
import wave, numpy as np
import math
import scipy.signal as ss
ds=[]
for name in ("01","02","03"):
    w=wave.open(f"/home/thinh/ctf/bypassctf/artifacts/extracted/56/Transmission_{name}.wav")
    ds.append(np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64))
def hp(x): return x-ss.savgol_filter(x,101,3)
n=[hp(x) for x in ds]
L=1600
# burst positions from the union: use 03's deviating regions (bursts are common events).
# Detect bursts generically: windows where max(|n_i| corr) high... Instead use the known
# 03 burst list extended: detect per file and merge.
def bursts_of(x):
    a=ss.hilbert(x)
    ph=np.unwrap(np.angle(a))
    inst=np.diff(ph)*24000/(2*math.pi)
    dev=np.abs(inst-700)>200
    idx=np.where(dev)[0]
    if len(idx)==0: return []
    splits=np.where(np.diff(idx)>48)[0]
    runs=[]; s=idx[0]
    for p in splits:
        runs.append((s, idx[p]-s+1)); s=idx[p+1]
    runs.append((s, idx[-1]-s+1))
    return [(s,l) for s,l in runs if l>800]
allb=set()
for x in ds:
    for s,l in bursts_of(x): allb.add((s//400,l))
print("burst slots:", len(allb))
pairs=[]
for s,l in sorted(allb):
    st=s*400
    c12=np.corrcoef(n[0][st:st+L],n[1][st:st+L])[0,1]
    c13=np.corrcoef(n[0][st:st+L],n[2][st:st+L])[0,1]
    c23=np.corrcoef(n[1][st:st+L],n[2][st:st+L])[0,1]
    best=max((c12,'12'),(c13,'13'),(c23,'23'))
    pairs.append((s, best[1], round(best[0],2)))
print("pairs:", pairs)
import collections
print(collections.Counter(p[1] for p in pairs))
