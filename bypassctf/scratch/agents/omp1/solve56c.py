#!/usr/bin/env python3
"""56: get the clean per-burst pair sequence; try trit/bit decodings."""
import wave, numpy as np, math
import scipy.signal as ss
w=[]
for name in ("01","02","03"):
    ww=wave.open(f"/home/thinh/ctf/bypassctf/artifacts/extracted/56/Transmission_{name}.wav")
    w.append(np.frombuffer(ww.readframes(ww.getnframes()),dtype=np.int16).astype(np.float64))
def hp(x): return x-ss.savgol_filter(x,101,3)
n=[hp(x) for x in w]
L=1600
# detect bursts via envelope of highpassed? Use correlation approach: scan step 800, L=1600,
# mark windows whose best corr > 0.9; group consecutive.
marks=[]
for s in range(0,len(n[0])-L,L//2):
    c12=np.corrcoef(n[0][s:s+L],n[1][s:s+L])[0,1]
    c13=np.corrcoef(n[0][s:s+L],n[2][s:s+L])[0,1]
    c23=np.corrcoef(n[1][s:s+L],n[2][s:s+L])[0,1]
    m=max(c12,c13,c23)
    if m>0.9:
        which='12' if m==c12 else ('13' if m==c13 else '23')
        marks.append((s,which,m))
# group consecutive marks with same which
groups=[]
cur=None
for s,which,m in marks:
    if cur and which==cur[1] and s-cur[0]<L*2:
        cur=(cur[0],which,cur[2],s)
    else:
        if cur: groups.append(cur)
        cur=(s,which,m,s)
if cur: groups.append(cur)
print("groups:", len(groups))
for g in groups: print(g[0], g[1], round(g[2],2))
import json
json.dump([(g[0],g[1]) for g in groups], open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/56_groups.json","w"))
