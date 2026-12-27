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
tot=P.sum(axis=0); conf=(np.max(P[:4],axis=0)+np.max(P[4:],axis=0))/(tot+1e-12)

gaps=[(0,240),(10080,10464),(64208,64704),(118320,118784),(172400,172800),(226416,226832),(258928,259392),(313120,313616),(367232,367648),(421392,421680)]
bursts=[(gaps[k][1], gaps[k+1][0]) for k in range(len(gaps)-1)]

def decode_burst(s,e):
    # find samples with conf>0.8, and use class at those
    # scan transitions from s
    changes=[s]
    i=s
    while i < e-30:
        if cls[i+1]!=cls[i]:
            # ensure new class stable 20 samples and conf high
            if i+25 < e and np.all(cls[i+1:i+20]==cls[i+1]) and conf[min(i+15,e-1)]>0.6:
                changes.append(i+1); i+=25; continue
        i+=1
    changes.append(e)
    # get class for each segment using majority over samples with conf>0.75
    segs=[]
    for a0,b0 in zip(changes[:-1],changes[1:]):
        if b0-a0 < 25: continue
        m = (a0+b0)//2
        c = int(cls[m])
        # determine confidence-weighted class in inner 60%
        lo = a0 + (b0-a0)//5; hi2 = b0 - (b0-a0)//5
        if hi2<=lo: lo,hi2=a0,b0
        cc = cls[lo:hi2]; cf = conf[lo:hi2]
        cc2 = cc[cf>0.6]
        if len(cc2)==0: continue
        vals,counts=np.unique(cc2,return_counts=True)
        c=int(vals[np.argmax(counts)])
        segs.append([a0,b0,c])
    # merge tiny glitch segments (<120 samples) into neighbor if model says
    # now expand into symbols using duration model
    syms=[]; idx=0; t_start=s
    AVG = (615+492)/2
    for a0,b0,c in segs:
        d = b0-a0
        n = max(1, int(round(d/AVG)))
        for k in range(n):
            syms.append(c)
    return syms, segs

for bi,(s,e) in enumerate(bursts):
    syms, segs = decode_burst(s,e)
    ss = ''.join('%X'%v for v in syms)
    print(f"burst {bi} [{s}..{e}] len={e-s} nseg={len(segs)} nsym={len(syms)}")
    print("  syms:", ss)
