import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
# Use mid channel? L and R differ. Try each
for chname, sig in [("mid", x.mean(axis=1)), ("L", x[:,0].astype(float)), ("R", x[:,1].astype(float))]:
    freqs = np.fft.rfftfreq(4096, 1/sr)
    LOW = [679.7, 751.0, 830.8, 917.9]
    HIGH = [1181.0, 1303.1, 1442.2, 1592.3]
    # Goertzel power at exact freqs for 600-sample windows, hop 100
    def power(seg, f):
        n = len(seg); k = f/sr
        ph = np.exp(-2j*np.pi*k*np.arange(n))
        return abs(np.dot(seg*np.hanning(n), ph))**2
    win=480; hop=120
    cls=[]
    for st in range(0, len(sig)-win, hop):
        seg = sig[st:st+win]
        lp = [power(seg,f) for f in LOW]; hp=[power(seg,f) for f in HIGH]
        li=int(np.argmax(lp)); hi=int(np.argmax(hp))
        # confidence
        cls.append((st, li, hi, lp[li]/ (sum(lp)+1e-9), hp[hi]/(sum(hp)+1e-9)))
    # compress into runs: classify by stability; just print first 40 with labels
    print(f"=== {chname} ===")
    chars = []
    for st, li, hi, lc, hc in cls[:45]:
        chars.append(f"{li*4+hi:X}")
    print("first 45 windows (hop120):", " ".join(chars))
