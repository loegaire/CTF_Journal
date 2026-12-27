import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

CH=" .:-=+*#%@"
for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=1024
    ncols=100
    hop=(len(d)-nfft)//ncols
    cols=[]
    for c in range(ncols):
        seg=d[c*hop:c*hop+nfft]*np.hanning(nfft)
        sp=np.abs(np.fft.rfft(seg, 2048))
        fr=np.fft.rfftfreq(2048,1/sr)
        rows=[]
        for r in range(40):  # 0..12000 in 300Hz bins
            f0=r*300; f1=(r+1)*300
            m=sp[(fr>=f0)&(fr<f1)].max() if ((fr>=f0)&(fr<f1)).any() else 0
            rows.append(m)
        cols.append(rows)
    M=np.array(cols).T
    M=20*np.log10(M+1e-3); M=(M-M.max()+70).clip(0,70)/70
    print(f"===== file {i}: 0..12000Hz, 300Hz/row, 100 time cols =====")
    for r in range(39,-1,-1):
        line="".join(CH[int(M[r,c]*9)] for c in range(ncols))
        print(f"{r*300+150:5d} |{line}|")
    print("time 0 ->", round(len(d)/sr,2), "s")
