#!/usr/bin/env python3
"""56 The Silence of Fireflies: extract per-burst FSK frequencies, map to bits."""
import wave, numpy as np, math, json
import scipy.signal as ss

def load(name):
    w=wave.open(f"/home/thinh/ctf/bypassctf/artifacts/extracted/56/Transmission_{name}.wav")
    n=w.getnframes(); sr=w.getframerate()
    return np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64), sr

def bursts(d):
    env=np.abs(d)
    on=env>1000
    idx=np.where(on)[0]
    if len(idx)==0: return []
    splits=np.where(np.diff(idx)>4)[0]
    runs=[]; s=idx[0]
    for p in splits:
        runs.append((s, idx[p]-s+1)); s=idx[p+1]
    runs.append((s, idx[-1]-s+1))
    # merge runs separated by <=4 already handled; merge tiny gaps differently? keep
    return runs

def burst_freq(d, start, ln):
    blk=d[start:start+ln]
    if len(blk)<16: return None
    a=ss.hilbert(blk)
    ph=np.unwrap(np.angle(a))
    inst=np.diff(ph)*24000/(2*math.pi)
    return float(np.median(inst))

for name in ("01","02","03"):
    d,sr=load(name)
    bs=bursts(d)
    freqs=[burst_freq(d,s,l) for s,l in bs]
    freqs=[f for f in freqs if f is not None]
    print(name, "bursts:", len(bs), "freq min/max:", round(min(freqs)), round(max(freqs)))
    print("  first 30:", [round(f) for f in freqs[:30]])
    json.dump({"bursts": [[int(s),int(l)] for s,l in bs], "freqs": freqs},
              open(f"/home/thinh/ctf/bypassctf/scratch/agents/omp1/56_{name}.json","w"))
