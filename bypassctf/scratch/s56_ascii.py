import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

CH=" .:-=+*#%@"
for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    print(f"===== file {i} ASCII spectrogram (0..4000Hz, 100 time cols) =====")
    nfft=1024; hop=len(d)//100
    cols=[]
    for c in range(100):
        s=c*hop
        seg=d[s:s+nfft]*np.hanning(nfft)
        sp=np.abs(np.fft.rfft(seg, 2048))
        fr=np.fft.rfftfreq(2048,1/sr)
        # bins 0..4000Hz into 32 rows
        rows=[]
        for r in range(32):
            f0=r*125; f1=(r+1)*125
            m=sp[(fr>=f0)&(fr<f1)].max() if ((fr>=f0)&(fr<f1)).any() else 0
            rows.append(m)
        cols.append(rows)
    M=np.array(cols).T
    M=20*np.log10(M+1e-3); M=(M-M.max()+70).clip(0,70)/70
    for r in range(31,-1,-1):
        line="".join(CH[int(M[r,c]*9)] for c in range(100))
        print(f"{r*125:5d}Hz |{line}|")
    print("time:", "0"*100, "->", round(len(d)/sr,2), "s")
