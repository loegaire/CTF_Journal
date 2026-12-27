import wave, numpy as np, scipy.signal as ss
sr=24000
def load(n):
    w=wave.open(f'/home/thinh/ctf/bypassctf/artifacts/extracted/56/Transmission_{n}.wav')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)
t=np.arange(233520)/sr
def save(fn,y):
    y=y/ (np.abs(y).max()+1e-9) *0.9
    y=ss.resample_poly(y,2,3)
    w=wave.open(fn,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
for n in ('01','02','03'):
    x=load(n)
    sos=ss.butter(8,[2200,8050],'band',fs=sr,output='sos')
    h=ss.sosfiltfilt(sos,x)
    for fc in (5100,5150,5050):
        y=h*np.cos(2*np.pi*fc*t)
        sos2=ss.butter(8,2900,'low',fs=sr,output='sos')
        m=ss.sosfiltfilt(sos2,y)
        save(f'DM_{n}_{fc}.wav', m)
print('ok')
