import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
LOW = [697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS = np.array(LOW+HIGH)*8000/8200

def analyze(sig, name, W=60):
    sig = sig.astype(np.float64); N=len(sig); t=np.arange(N)
    P=[]
    for f in FREQS:
        z = sig*np.exp(-2j*np.pi*f*t/sr)
        c = np.cumsum(np.concatenate([[0], z]))
        env = (c[W:]-c[:-W])/W
        env = np.concatenate([np.zeros(W//2), env, np.zeros(W-W//2)])[:N]
        P.append(np.abs(env)**2)
    P=np.array(P)
    li=np.argmax(P[:4],axis=0); hi=np.argmax(P[4:],axis=0)
    cls=li*4+hi; tot=P.sum(axis=0); conf=(np.max(P[:4],axis=0)+np.max(P[4:],axis=0))/(tot+1e-12)
    # find changes with stability requirement
    changes=[]; i=0
    while i < N-1:
        if cls[i+1]!=cls[i]:
            # require new class stable for 50 samples
            if i+60 < N and np.all(cls[i+1:i+60]==cls[i+1]) and conf[i+30]>0.6:
                changes.append(i+1); i+=80
            else:
                i+=1
        else: i+=1
    print(f"=== {name} === changes {len(changes)}")
    print("first30 changes:", changes[:30])
    print("first30 intervals:", np.diff(changes[:31]))
    # decode classes at centers between changes
    syms=[]
    for a,b in zip(changes[:-1], changes[1:]):
        c0=(a+b)//2
        seg=sig[max(0,c0-60):c0+60]
        v,cf=__import__('builtins').print if False else (None,None)
    return changes, cls, conf

for nm, s in [("L", x[:,0]), ("R", x[:,1])]:
    analyze(s, nm)
