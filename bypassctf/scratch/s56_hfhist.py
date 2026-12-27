import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=1024; hop=240  # 10ms hop
    win=np.hanning(nfft)
    bins=np.fft.rfftfreq(nfft,1/sr)
    sel=(bins>=5000)&(bins<=8200)
    fb=bins[sel]
    dom=[]
    for k in range(0,len(d)-nfft,hop):
        seg=d[k:k+nfft]*win
        sp=np.abs(np.fft.rfft(seg))[sel]
        if sp.max()<200:
            dom.append(None); continue
        # centroid of top-energy bins (weights)
        idx=np.argsort(sp)[-5:]
        dom.append(float(fb[idx[np.argmax(sp[idx])]]))
    freqs=[f for f in dom if f]
    print(f"=== file {i}: frames {len(dom)} active {len(freqs)}")
    h=np.histogram(freqs, bins=32, range=(5000,8200))
    for c,(a,b) in zip(h[0], zip(h[1][:-1],h[1][1:])):
        print(f"  {a:.0f}-{b:.0f}Hz: {'#'*(c//3)} {c}")
