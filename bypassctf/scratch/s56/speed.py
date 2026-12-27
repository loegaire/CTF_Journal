import wave, numpy as np, scipy.signal as ss
sr=24000; t=np.arange(233520)/sr
def load(n):
    w=wave.open(f'/home/thinh/ctf/bypassctf/artifacts/extracted/56/Transmission_{n}.wav')
    return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)
def wavwrite(fn,y,srr=16000):
    y=y/(np.abs(y).max()+1e-9)*0.9
    w=wave.open(fn,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(srr)
    w.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes()); w.close()
for n in ('01','02','03'):
    x=load(n)
    h=ss.sosfiltfilt(ss.butter(8,[2200,8050],'band',fs=sr,output='sos'), x)
    m=ss.sosfiltfilt(ss.butter(8,2900,'low',fs=sr,output='sos'), h*np.cos(2*np.pi*5100*t))
    for num,den,tag in ((1,2,'x2'),(2,3,'x1.5'),(3,4,'x1.33'),(4,3,'x0.75'),(2,1,'x0.5')):
        y=ss.resample_poly(m,num,den)
        # write at 16000 sampling regardless of effective speed
        wavwrite(f'SP_{n}_{tag}.wav', y)
print('ok')
