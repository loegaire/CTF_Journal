import wave, numpy as np, scipy.signal as ss, sys
def load(n):
    w=wave.open(f'/home/thinh/ctf/bypassctf/artifacts/extracted/56/Transmission_{n}.wav')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)
sr=24000
def bandpass(x,fl,fh):
    if fh>=sr/2: fh=sr/2-200
    sos=ss.butter(8,[fl,fh],'band',fs=sr,output='sos'); return ss.sosfiltfilt(sos,x)
def shift_to_baseband(x, fc):
    # translate spectrum down by fc: use analytic signal, complex mix, take real
    z=ss.hilbert(x)*np.exp(-2j*np.pi*fc*np.arange(len(x))/sr)
    return z.real
def save(fn,y):
    y=y/np.abs(y).max()*0.9
    y=ss.resample_poly(y,2,3)
    w=wave.open(fn,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
for n in ('01','02','03'):
    x=load(n)
    hi=bandpass(x,5450,8000)
    for fc in (4700,5000,5450):
        save(f'SH_{n}_hi{fc}.wav', shift_to_baseband(hi,fc))
    lo=bandpass(x,2250,4700)
    for fc in (2250,2000):
        save(f'SH_{n}_lo{fc}.wav', shift_to_baseband(lo,fc))
print('ok')
