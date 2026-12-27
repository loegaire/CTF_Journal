import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    n=np.arange(len(d))
    # fit exact frequency: use long FFT on active samples only
    # measure at 700.0, 700.2 ...
    best=(0,0)
    for f in np.arange(699.0,701.5,0.02):
        z=d*np.exp(-2j*np.pi*f*n/sr)
        amp=abs(z.mean())
        if amp>best[0]: best=(amp,f)
    f0=best[1]
    print(f"=== file {i}: best tone freq {f0:.2f} Hz (amp {best[0]:.1f})")
    base=d*np.exp(-2j*np.pi*f0*n/sr)
    F=np.fft.fft(base); fr=np.fft.fftfreq(len(base),1/sr)
    base=np.fft.ifft(np.where(np.abs(fr)<150, F, 0))
    amp=np.abs(base); ph=np.angle(base)
    med=np.median(amp[amp>100]); on=amp>med*0.5
    ch=np.diff(on.astype(int)); starts=np.where(ch==1)[0]+1; ends=np.where(ch==-1)[0]+1
    if on[0]: starts=np.concatenate(([0],starts))
    if on[-1]: ends=np.concatenate((ends,[len(d)]))
    m=min(len(starts),len(ends))
    # phase at middle of each symbol
    phs=[]
    for j in range(m):
        s,e=starts[j],ends[j]
        if e-s<sr*0.05: continue
        mid=(s+e)//2
        # average phase over middle 20ms
        z=base[mid-240:mid+240].mean()
        phs.append(round(float(np.angle(z)),2))
    print("  mid-symbol phase (rad):", " ".join(f"{p:+.2f}" for p in phs[:60]))
