import wave, numpy as np
from PIL import Image

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

def mask(d, sr, f0, f1, ncols=600, nrows=80, pct=55):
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
    th=np.percentile(R,pct)
    return (R>th).astype(np.uint8)*255

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    top=mask(d,sr,5450,8150)
    bot=mask(d,sr,2300,5050)
    img=np.vstack([top, np.zeros((6,top.shape[1]),np.uint8), bot])
    Image.fromarray(255-img).resize((1200, (top.shape[0]*2+6)*3)).save(f"/home/thinh/ctf/bypassctf/scratch/56_text_{i}.png")
    print(i, "saved")
