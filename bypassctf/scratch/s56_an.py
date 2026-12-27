import wave, numpy as np
from PIL import Image

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

def stft_img(d, sr, out, nfft=1024, hop=None, fmax=None):
    if hop is None: hop=nfft//4
    n=len(d); win=np.hanning(nfft)
    nf=(n-nfft)//hop
    S=np.empty((nf, nfft//2+1))
    for i in range(nf):
        seg=d[i*hop:i*hop+nfft]*win
        S[i]=np.abs(np.fft.rfft(seg))
    S=20*np.log10(S+1e-6)
    S=(S-S.max()+80).clip(0,80)/80
    if fmax:
        k=int(fmax/(sr/2)*(nfft//2))
        S=S[:,:k]; S=S[:,::-1]
    img=(S.T[::-1]*255).astype(np.uint8)
    Image.fromarray(img).resize((1200, 500)).save(out)

for i in (1,2,3):
    fn=f"Transmission_0{i}.wav"
    d,sr=load(fn)
    print(i, "sr", sr, "len", len(d), "dur", round(len(d)/sr,3), "min", d.min(), "max", d.max())
    # top freqs
    sp=np.abs(np.fft.rfft(d[:sr*2])); fr=np.fft.rfftfreq(sr*2,1/sr)
    idx=np.argsort(sp)[-12:][::-1]
    print("  top:", [(round(fr[k],1), int(sp[k])) for k in idx[:10]])
    print("  unique count:", len(np.unique(d)))
    # check LSB
    u=d.astype(np.int64)
    lsb=u&1
    print("  lsb mean:", lsb.mean(), "unique values:", len(np.unique(u)))
    stft_img(d, sr, f"/home/thinh/ctf/bypassctf/scratch/56_spec_{i}.png")
