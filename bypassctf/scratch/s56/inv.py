import wave, numpy as np, scipy.signal as ss
sr=24000; t=np.arange(233520)/sr
def load(n):
    w=wave.open(f'/home/thinh/ctf/bypassctf/artifacts/extracted/56/Transmission_{n}.wav')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)
def save(fn,y):
    y=y/(np.abs(y).max()+1e-9)*0.9
    y=ss.resample_poly(y,2,3)
    w=wave.open(fn,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
for n in ('01','02','03'):
    x=load(n)
    sos=ss.butter(8,[2200,8050],'band',fs=sr,output='sos'); h=ss.sosfiltfilt(sos,x)
    m=(h*np.cos(2*np.pi*5100*t)); sos2=ss.butter(8,2900,'low',fs=sr,output='sos'); m=ss.sosfiltfilt(sos2,m)
    for fc in (1600,1550,1650,1700):
        z=ss.hilbert(m)
        inv = m*np.cos(2*np.pi*2*fc*t) + z.imag*np.sin(2*np.pi*2*fc*t)
        save(f'INV_{n}_{fc}.wav', inv)
print('ok')
