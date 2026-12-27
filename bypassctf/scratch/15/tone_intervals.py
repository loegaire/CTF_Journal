import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
ALL=LOW+HIGH
FREQS=np.array(ALL)*8000/8200
a,b = 9500, 20000
win=32; hop=8
w=np.hanning(win)
pos=np.arange(a,b-win,hop)
P=np.zeros((len(pos),8))
for i,st in enumerate(pos):
    seg=sig[st:st+win]
    for j,f in enumerate(FREQS):
        ph=np.exp(-2j*np.pi*(f/sr)*np.arange(win))
        P[i,j]=abs(np.dot(seg*w,ph))**2
P=P/(win**2)*4
med=np.median(P)
# threshold: tone active if power > 0.15*max
maxp=P.max()
print("maxp",maxp,"med",med)
names=['697','770','852','941','1209','1336','1477','1633']
for j,nm in enumerate(names):
    on = P[:,j] > 0.12*maxp
    # intervals
    ints=[]
    i=0
    while i<len(on):
        if on[i]:
            k=i
            while k<len(on) and on[k]: k+=1
            if k-i >= 3:
                ints.append((pos[i], pos[k-1]+win))
            i=k
        else: i+=1
    print(f"{nm:5s}: " + " ".join(f"[{s}-{e}]" for s,e in ints[:40]))
