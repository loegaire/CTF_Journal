#!/usr/bin/env python3
"""Refine: use page pilot (symbol=256? pilot=256 frames maybe a known symbol) to detect
inversion; estimate a,b per frame with proper dechirp; page layout: pilot, low idx, high
idx, 32 observations."""
import json, wave, math, numpy as np

meta=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/61_meta.json"))
reg=meta["register"]
SR=reg["sample_rate"]; SF=reg["symbol_frames"]; spp=reg["symbols_per_page"]
pages=reg["page_count"]
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
total_symbols=pages*spp
start=n-total_symbols*SF
seg=z[start:start+total_symbols*SF]
arr=seg.reshape(pages, spp, SF)
# per page: symbol 0 = pilot (256 frames?) - pilot=256 might be the PILOT SYMBOL VALUE
# page_layout: pilot, low page index, high page index, 32 observations => spp=35 = 1+2+32.
# pilot symbol = 256? "pilot": 256. So first symbol of each page is the pilot (symbol 256).
# Use pilot to detect inversion: pilot expected a=15,b=1 (17*15+1=256).
# For each frame decode (a,b) by correlating instantaneous frequency against the model.
ph=np.unwrap(np.angle(arr), axis=2)
results=np.zeros((pages,spp), dtype=int)
conf=np.zeros((pages,spp), dtype=float)
for a in range(16):
    for b in range(17):
        symv=a*17+b
        if symv>256: continue
        # expected instantaneous rate at sample n (0..94 between n and n+1):
        # phi[n+1]-phi[n] = 2pi*(700+320a+250b*n/96)/24000
        nn=np.arange(SF-1)
        rate=2*math.pi*(700+320*a+250*b*nn/96)/SR
        # match: correlate inst freq (unwrapped dphi) with rate
        pass
# vectorized: inst freq matrix IF[p,s,n]
inst=ph[:,:,1:]-ph[:,:,:-1]  # pages,spp,SF-1 : already unwrapped within frame
# but unwrap is per-frame over time so dphi continuous; values near 2pi*f/SR (f up to 9500/24000*2pi=2.48 rad) fine
nn=np.arange(SF-1, dtype=np.float64)
best=np.full((pages,spp), -1, dtype=int)
bestscore=np.full((pages,spp), -1e9)
for a in range(16):
    for b in range(17):
        symv=a*17+b
        if symv>256: continue
        rate=2*math.pi*(700+320*a+250*b*nn/96)/SR
        # score = -sum (inst - rate)^2 ; also try inverted (orientation flip: conj =>
        # inst -> -rate)
        e1=-((inst-rate[None,None,:])**2).sum(axis=2)
        e2=-((inst+rate[None,None,:])**2).sum(axis=2)
        sc=np.maximum(e1,e2)
        m=sc>bestscore
        best=np.where(m, symv, best)
        bestscore=np.where(m, sc, bestscore)
np.save("/home/thinh/ctf/bypassctf/scratch/agents/omp1/61_syms2.npy", best)
print("pilot syms per page (first 10):", best[:10,0])
print("page idx syms:", best[:10,1], best[:10,2])
print("symbol range:", best.min(), best.max())
print("sample obs row:", best[0,3:10])
