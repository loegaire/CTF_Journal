import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
L = x[:,0].astype(np.float64); R = x[:,1].astype(np.float64)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
freqs=np.fft.rfftfreq(32768,1/sr)

def peaks(seg):
    sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),32768))
    ml=(freqs>550)&(freqs<1050); mh=(freqs>1050)&(freqs<1800)
    fl=freqs[np.argmax(sp*ml)]; fh=freqs[np.argmax(sp*mh)]
    return fl,fh,sp[np.argmax(sp*ml)],sp[np.argmax(sp*mh)]

for k in range(6):
    c = 240 + k*615 + 307
    seg=L[c-250:c+250]; segR=R[c-250:c+250]
    lf,lh,lm,lmh=peaks(seg); rf,rh,rm,rmh=peaks(segR)
    print(f"sym{k} L: low={lf:7.2f} high={lh:7.2f} | R: low={rf:7.2f} high={rh:7.2f}")
    # cross check: fft peaks in L up to 4000
    spL=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),32768))
    top=np.argsort(spL)[-8:][::-1]
    print("    L top freqs:", [(round(float(freqs[i]),1), int(spL[i])) for i in top[:8]])
