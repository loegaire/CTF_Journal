import wave, numpy as np, scipy.signal as ss
sr=24000; t=np.arange(233520)/sr
def load(n):
    w=wave.open(f'/home/thinh/ctf/bypassctf/artifacts/extracted/56/Transmission_{n}.wav')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)
def save(fn,y,srr=16000):
    y=y/(np.abs(y).max()+1e-9)*0.9
    y=ss.resample_poly(y,2,3)
    w=wave.open(fn,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(srr)
    w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
for n in ('01','02','03'):
    x=load(n)
    for tag,(lo,hi),flip in (('USB',(5400,8050),False),('LSB',(2150,4800),True)):
        b=ss.sosfiltfilt(ss.butter(8,[lo,hi],'band',fs=sr,output='sos'), x)
        z=ss.hilbert(b)*np.exp(-2j*np.pi*5100*t)
        s=z.conj() if flip else z
        y=ss.sosfiltfilt(ss.butter(8,2900,'low',fs=sr,output='sos'), s.real)
        save(f'SB_{tag}_{n}.wav', y)
print('ok')
