import wave, numpy as np
from PIL import Image

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=2048; hop=nfft//8
    win=np.hanning(nfft)
    bins=np.fft.rfftfreq(nfft,1/sr)
    sel=(bins>=5000)&(bins<=8200)
    nf=(len(d)-nfft)//hop
    S=np.empty((nf,sel.sum()))
    for k in range(nf):
        seg=d[k*hop:k*hop+nfft]*win
        S[k]=np.abs(np.fft.rfft(seg))[sel]
    S=20*np.log10(S+1e-9)
    lo,hi=np.percentile(S,40),np.percentile(S,99.7)
    S=((S-lo)/(hi-lo)).clip(0,1)
    img=(S.T[::-1]*255).astype(np.uint8)
    Image.fromarray(img).resize((1600, 300)).save(f"/home/thinh/ctf/bypassctf/scratch/56_hfzoom_{i}.png")
    print(i, S.shape)
