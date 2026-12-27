import wave, numpy as np
from PIL import Image

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=4096; hop=nfft//8
    win=np.hanning(nfft)
    nf=(len(d)-nfft)//hop
    # HF range 1000..8000Hz
    bins=np.fft.rfftfreq(nfft,1/sr)
    sel=(bins>=800)&(bins<=8000)
    S=np.empty((nf, sel.sum()))
    for k in range(nf):
        seg=d[k*hop:k*hop+nfft]*win
        S[k]=np.abs(np.fft.rfft(seg))[sel]
    S=20*np.log10(S+1e-6)
    S=(S-S.max()+90).clip(0,90)/90
    img=(S.T[::-1]*255).astype(np.uint8)
    Image.fromarray(img).resize((1400, int(img.shape[0]*1400/img.shape[1]*0.8))).save(f"/home/thinh/ctf/bypassctf/scratch/56_hf_{i}.png")
    print(i, "saved", S.shape)
