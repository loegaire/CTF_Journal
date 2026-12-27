import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
freqs=np.fft.rfftfreq(32768,1/sr)
for k in range(16):
    c = 240 + k*615 + 307
    seg = sig[c-250:c+250]
    sp = np.abs(np.fft.rfft(seg*np.hanning(len(seg)), 32768))
    ml=(freqs>600)&(freqs<1000); mh=(freqs>1100)&(freqs<1700)
    fl=freqs[np.argmax(sp*ml)]; fh=freqs[np.argmax(sp*mh)]
    # check for other peaks
    li=int(np.argmin(np.abs(FREQS[:4]-fl))); hi=int(np.argmin(np.abs(FREQS[4:]-fh)))
    # second strongest in each band
    print(f"sym{k:2d} c={c:5d} low={fl:7.2f} (idx{li}) high={fh:7.2f} (idx{hi}) Aclass={li*4+hi:X}  low5={FREQS[li]:.1f} high5={FREQS[4+hi]:.1f}")
