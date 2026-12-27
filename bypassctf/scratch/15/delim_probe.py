import sys, numpy as np
from scipy.io import wavfile
from scipy import signal

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
t=np.arange(N)
# precise freq of single tone in 10200..10400
seg=sig[10200:10400]*np.hanning(200)
sp=np.abs(np.fft.rfft(seg, 65536))
fr=np.fft.rfftfreq(65536,1/sr)
m=(fr>500)&(fr<900)
i=np.argmax(sp*m)
print("single tone peak freq:", fr[i], "power", sp[i])
# also a DTMF tone freq precise: 10500..11000 (852 and 1336)
seg2=sig[10500:11000]*np.hanning(500)
sp2=np.abs(np.fft.rfft(seg2, 65536))
for lo,hi,nm in [(600,1000,'low'),(1100,1700,'high')]:
    m=(fr>lo)&(fr<hi); i=np.argmax(sp2*m); print("sym16",nm,fr[i], sp2[i])
# demod 680, 852, 1336 with LP 25Hz
b,a=signal.butter(4, 25/(sr/2))
for f in [680.0, 852*8000/8200, 1336*8000/8200, 697*8000/8200]:
    z=sig*np.exp(-2j*np.pi*f*t/sr); p=np.abs(signal.filtfilt(b,a,z))**2
    # print around 9900..10700 every 32
    vals=[(int(s), int(p[s])) for s in range(9900,10700,32)]
    print(f"f={f:.1f}:", " ".join(f"{s}:{v//1000000}" for s,v in vals))
