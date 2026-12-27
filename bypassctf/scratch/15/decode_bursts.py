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
li=np.argmax(P[:4],axis=0); hi=np.argmax(P[4:],axis=0)
cls=li*4+hi
tot=P.sum(axis=0)
conf=(np.max(P[:4],axis=0)+np.max(P[4:],axis=0))/(tot+1e-12)

gaps=[(0,240),(10080,10464),(64208,64704),(118320,118784),(172400,172800),(226416,226832),(258928,259392),(313120,313616),(367232,367648),(421392,421680)]
bursts=[]
for k in range(len(gaps)-1):
    a0=gaps[k][1]; b0=gaps[k+1][0]
    bursts.append((a0,b0))
print("bursts:", bursts)
for bi,(s,e) in enumerate(bursts):
    # trim edges to where conf high
    # find first/last sample where conf>0.8 sustained
    idx=np.where(conf[s:e]>0.85)[0]
    fs,fe = s+idx[0], s+idx[-1]
    print(f"burst {bi}: raw {s}..{e} len={e-s}; high-conf {fs}..{fe} len={fe-fs}")
    # class change points within
    changes=[]; i=max(s,fs-100)
    while i < min(e,fe+100)-40:
        if cls[i+1]!=cls[i] and np.all(cls[i+1:i+30]==cls[i+1]) and conf[i+20]>0.8:
            changes.append(i+1); i+=40
        else: i+=1
    durs=np.diff(changes)
    print(f"   changes={len(changes)} first={changes[:6]} durs={durs[:16].tolist()}")
