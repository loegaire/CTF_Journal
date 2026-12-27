import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=1024; ncols=150; hop=(len(d)-nfft)//ncols
    sel=(np.fft.rfftfreq(nfft,1/sr)>=2000)&(np.fft.rfftfreq(nfft,1/sr)<=8300)
    M=np.empty((ncols, sel.sum()))
    for c in range(ncols):
        seg=d[c*hop:c*hop+nfft]*np.hanning(nfft)
        M[c]=np.abs(np.fft.rfft(seg))[sel]**2
    M=10*np.log10(M+1e-9)
    lo=np.percentile(M,30); hi=np.percentile(M,90)
    N=((M-lo)/(hi-lo)).clip(0,1)
    # aggregate freq into 40 rows
    rows=40
    R=np.empty((ncols,rows))
    for r in range(rows):
        a=r*N.shape[1]//rows; b=(r+1)*N.shape[1]//rows
        R[:,r]=N[:,a:b].mean(axis=1)
    CH=" .:-=+*#%@"
    print(f"===== file {i}: noise map 2000-8300Hz (top=8.3k), x=time(150 cols) =====")
    for r in range(rows-1,-1,-1):
        print(f"{2000+r*157:5d}|"+"".join(CH[int(R[c,r]*9)] for c in range(ncols))+"|")
