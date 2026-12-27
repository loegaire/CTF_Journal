import wave, numpy as np
from PIL import Image

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    # quiet mask: |d| small; find runs where local rms (5ms) < 40
    k=120
    e=np.sqrt(np.convolve(d*d, np.ones(k)/k, mode='same'))
    quiet=e<40
    print(f"=== file {i}: quiet fraction {quiet.mean():.3f}")
    # histogram of abs amplitude for quiet samples
    qv=d[quiet]
    print("  quiet samples:", len(qv), "max abs:", np.abs(qv).max() if len(qv) else 0, "rms", np.sqrt((qv**2).mean()) if len(qv) else 0)
    # build image: amplify quiet samples *10, zero loud
    out=d.copy(); out[~quiet]=0; out=np.clip(out*10, -32768, 32767)
    w=wave.open(f"/home/thinh/ctf/bypassctf/scratch/56_quiet_{i}.wav",'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(out.astype(np.int16).tobytes()); w.close()
    # spectrogram of quiet-only signal (0..4000)
    nfft=1024; hop=(len(out)-nfft)//100
    cols=[]
    for c in range(100):
        seg=out[c*hop:c*hop+nfft]*np.hanning(nfft)
        sp=np.abs(np.fft.rfft(seg,2048))
        fr=np.fft.rfftfreq(2048,1/sr)
        cols.append([sp[(fr>=r*200)&(fr<(r+1)*200)].max() for r in range(20)])
    M=np.log10(np.array(cols).T+1); M=(M-M.min())/(M.max()-M.min()+1e-9)
    CH=" .:-=+*#%@"
    print("  quiet-part spectrogram 0..4000Hz:")
    for r in range(19,-1,-1):
        print(f"{r*200+100:4d}|"+"".join(CH[int(M[r,c]*9)] for c in range(100))+"|")
