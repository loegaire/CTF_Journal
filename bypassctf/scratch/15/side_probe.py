import struct, sys, numpy as np
from scipy.io import wavfile
from scipy import signal

path=sys.argv[1]
sr, x = wavfile.read(path)
L=x[:,0].astype(np.float64); R=x[:,1].astype(np.float64)
sig=(L-R)/2
N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
freqs=np.fft.rfftfreq(65536,1/sr)

def peaks(c, half=250):
    seg=sig[c-half:c+half]
    sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),65536))
    ml=(freqs>550)&(freqs<1050); mh=(freqs>1050)&(freqs<1800)
    fl=freqs[np.argmax(sp*ml)]; fh=freqs[np.argmax(sp*mh)]
    li=int(np.argmin(np.abs(FREQS[:4]-fl))); hi=int(np.argmin(np.abs(FREQS[4:]-fh)))
    return li*4+hi, fl, fh

print("side pilot classes (grid 240+615k+307):")
out=[]; pairs=[]
for k in range(16):
    v,fl,fh=peaks(240+k*615+307)
    out.append(v); pairs.append((v,round(fl,1),round(fh,1)))
print(''.join('%X'%v for v in out))
print("distinct:", len(set(out)))
for p in pairs: print(p)
# find bursts in side via RMS
hp = sig - signal.filtfilt(*signal.butter(4, 500/(sr/2)), sig)
env = np.sqrt(np.abs(signal.filtfilt(*signal.butter(4, 60/(sr/2)), hp**2)))
print("side env: max", env.max(), "pct", np.percentile(env,[50,90,99,100]))
above = env > env.max()*0.35
runs=[]; i=0
while i<N:
    if above[i]:
        k=i
        while k<N and above[k]: k+=1
        if k-i>500: runs.append((i,k,k-i))
        i=k
    else: i+=1
print("side bursts:", runs)
