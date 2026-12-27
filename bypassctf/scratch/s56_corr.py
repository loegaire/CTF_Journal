import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    F=np.fft.rfft(d); fr=np.fft.rfftfreq(len(d),1/sr)
    hf=np.fft.irfft(np.where((fr>=2200)&(fr<=8200), F, 0), len(d))
    # 5ms HF rms
    k=int(0.005*sr)
    he=np.sqrt(np.convolve(hf*hf, np.ones(k)/k, mode='same'))
    # Morse on/off from 700Hz
    n=np.arange(len(d))
    base=d*np.exp(-2j*np.pi*700*n/sr)
    F2=np.fft.fft(base); fr2=np.fft.fftfreq(len(base),1/sr)
    base=np.fft.ifft(np.where(np.abs(fr2)<200, F2, 0))
    amp=np.abs(base); med=np.median(amp[amp>100]); on=amp>med*0.5
    ch=np.diff(on.astype(int)); starts=np.where(ch==1)[0]+1; ends=np.where(ch==-1)[0]+1
    if on[0]: starts=np.concatenate(([0],starts))
    if on[-1]: ends=np.concatenate((ends,[len(d)]))
    m=min(len(starts),len(ends))
    print(f"=== file {i}: symbol ON segments, HF energy during symbol & during following gap")
    rows=[]
    for j in range(m):
        s,e=starts[j],ends[j]
        if e-s<sr*0.02: continue
        h_on=he[s:e].mean()
        # gap to next
        g0=e; g1=starts[j+1] if j+1<m else len(d)
        h_off=he[g0:g1].mean() if g1>g0 else 0
        rows.append((round((e-s)/sr*1000), int(h_on), int(h_off), round((g1-g0)/sr*1000)))
    for r in rows:
        kind = "DASH" if r[0]>120 else "dot "
        print(f"  {kind} dur={r[0]:3d}ms hf_on={r[1]:5d} hf_gap={r[2]:5d} gap={r[3]:3d}ms")
