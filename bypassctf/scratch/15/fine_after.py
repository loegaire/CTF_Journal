import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
a,b = 9800, 13200
win=64; hop=32
w=np.hanning(win)
print("pos   lowfreq  lp      highfreq hp     class")
for st in range(a, b, hop):
    seg=sig[st:st+win]
    p=[]
    for f in FREQS:
        ph=np.exp(-2j*np.pi*(f/sr)*np.arange(win))
        p.append(abs(np.dot(seg*w, ph))**2)
    p=np.array(p)
    li=int(np.argmax(p[:4])); hi=int(np.argmax(p[4:]))
    print(f"{st:5d} L{li}({LOW[li]:4.0f}) {p[li]:8.0f}  H{hi}({HIGH[hi]:4.0f}) {p[4+hi]:8.0f}  cls={li*4+hi:X}  l2={sorted(p[:4])[-2]:8.0f} h2={sorted(p[4:])[-2]:8.0f}")
