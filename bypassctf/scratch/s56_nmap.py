import wave, numpy as np
from PIL import Image

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=1024; ncols=1200; hop=max(1,(len(d)-nfft)//ncols)
    bins=np.fft.rfftfreq(nfft,1/sr)
    sel=(bins>=2000)&(bins<=8300)
    fr=bins[sel]
    frames=range(0,len(d)-nfft,hop)
    M=np.empty((len(frames), sel.sum()))
    for k,pos in enumerate(frames):
        seg=d[pos:pos+nfft]*np.hanning(nfft)
        M[k]=np.abs(np.fft.rfft(seg))[sel]**2
    M=10*np.log10(M+1e-9)
    lo=np.percentile(M,35); hi=np.percentile(M,80)
    N=((M-lo)/(hi-lo)).clip(0,1)
    img=(N.T[::-1]*255).astype(np.uint8)
    Image.fromarray(img).resize((1200, 320)).save(f"/home/thinh/ctf/bypassctf/scratch/56_nmap_{i}.png")
    print(i, "saved", N.shape)
