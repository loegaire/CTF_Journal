import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
win=128; hop=16
freqs=np.fft.rfftfreq(16384, 1/sr)
for st in range(9900, 10600, hop):
    seg=sig[st:st+win]
    if len(seg)<win: break
    sp=np.abs(np.fft.rfft(seg*np.hanning(win), 16384))
    m=(freqs>500)&(freqs<1000); li=np.argmax(sp*m); lo=sp[li]; flo=freqs[li]
    m2=(freqs>1000)&(freqs<1800); hi=np.argmax(sp*m2); hmag=sp[hi]; fhi=freqs[hi]
    # rms
    rms=np.sqrt(np.mean(seg**2))
    print(f"{st:5d} rms={rms:6.0f} low={flo:7.1f} ({lo:8.0f}) high={fhi:7.1f} ({hmag:8.0f}) ratio={lo/(hmag+1e-9):7.1f}")
