import wave, numpy as np, scipy.signal as ss
w=wave.open('ALL_M.wav'); y=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float64)/32768.0
sr=16000
z=ss.hilbert(y)
for c in range(1200,2201,100):
    inv = y*np.cos(2*np.pi*2*c*np.arange(len(y))/sr) + z.imag*np.sin(2*np.pi*2*c*np.arange(len(y))/sr)
    inv=inv/(np.abs(inv).max()+1e-9)*0.9
    with wave.open(f'SW_{c}.wav','wb') as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((inv*32767).astype(np.int16).tobytes())
print('ok')
