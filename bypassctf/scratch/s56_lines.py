import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

def render(d, sr, f0, f1, ncols=240, nrows=22, thr=None):
    nfft=1024; hop=(len(d)-nfft)//ncols
    bins=np.fft.rfftfreq(nfft,1/sr)
    sel=(bins>=f0)&(bins<=f1)
    M=np.empty((ncols, sel.sum()))
    for c in range(ncols):
        seg=d[c*hop:c*hop+nfft]*np.hanning(nfft)
        M[c]=np.abs(np.fft.rfft(seg))[sel]**2
    L=10*np.log10(M+1e-9)
    R=np.empty((ncols,nrows))
    for r in range(nrows):
        a=r*L.shape[1]//nrows; b=(r+1)*L.shape[1]//nrows
        R[:,r]=L[:,a:b].mean(axis=1)
    R=R.T[::-1]
    if thr is None: thr=np.percentile(R,55)
    return R>thr

if __name__=="__main__":
    import sys
    i=int(sys.argv[1]); band=sys.argv[2]
    d,sr=load(f"Transmission_0{i}.wav")
    if band=="top": f0,f1=5450,8150
    else: f0,f1=2300,5050
    m=render(d,sr,f0,f1)
    for r in m:
        print("".join("#" if v else "." for v in r))
