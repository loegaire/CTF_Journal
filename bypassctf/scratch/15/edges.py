import sys, numpy as np
from scipy.io import wavfile
from scipy import signal

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
t=np.arange(N)
b,a=signal.butter(4, 30/(sr/2))
# total DTMF-band energy: use analytic bandpass 600-1700 via filter? simpler: sum demod powers but subtract noise floor
Psum=np.zeros(N)
for f in FREQS:
    z=sig*np.exp(-2j*np.pi*f*t/sr)
    Psum += np.abs(signal.filtfilt(b,a,z))**2
# also use RMS highpass
hp = sig - signal.filtfilt(*signal.butter(4, 500/(sr/2)), sig)
env = np.sqrt(signal.filtfilt(*signal.butter(4, 60/(sr/2)), hp**2))
thr = (env.max()*0.0 + 2500)  # mid between noise 1050 and tone 4400
above = env > 2500
# find runs
runs=[]; i=0
while i<N:
    if above[i]:
        k=i
        while k<N and above[k]: k+=1
        if k-i>500: runs.append((i,k))
        i=k
    else: i+=1
print("bursts by env>2500:", runs)
for (s,e) in runs:
    print(f"  {s}..{e} len={e-s} phase_mod615={s%615} mod1107={s%1107} endmod={e%1107}")
