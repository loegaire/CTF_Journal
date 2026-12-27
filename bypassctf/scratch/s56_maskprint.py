import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=1024; ncols=120; hop=(len(d)-nfft)//ncols
    bins=np.fft.rfftfreq(nfft,1/sr)
    sel=(bins>=2200)&(bins<=8200)
    M=np.empty((ncols, sel.sum()))
    for c in range(ncols):
        seg=d[c*hop:c*hop+nfft]*np.hanning(nfft)
        M[c]=np.abs(np.fft.rfft(seg))[sel]**2
    L=10*np.log10(M+1e-9)
    R=np.empty((ncols,48))
    for r in range(48):
        a=r*L.shape[1]//48; b=(r+1)*L.shape[1]//48
        R[:,r]=L[:,a:b].mean(axis=1)
    R=R.T[::-1]
    th=np.percentile(R,60)
    print(f"===== file {i}: binary noise mask 48 rows(hi freq top) x 120 cols(time) =====")
    for r in range(48):
        print("".join("#" if v>th else "." for v in R[r]))
