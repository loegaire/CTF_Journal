import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    n=np.arange(len(d))
    base=d*np.exp(-2j*np.pi*700*n/sr)
    F=np.fft.fft(base); fr=np.fft.fftfreq(len(base),1/sr)
    # lowpass 200Hz
    base=np.fft.ifft(np.where(np.abs(fr)<200, F, 0))
    amp=np.abs(base)
    # threshold at 50% of median active amplitude
    med=np.median(amp[amp>100])
    th=med*0.5
    on=amp>th
    # runs in samples
    ch=np.diff(on.astype(int))
    starts=np.where(ch==1)[0]+1
    ends=np.where(ch==-1)[0]+1
    if on[0]: starts=np.concatenate(([0],starts))
    if on[-1]: ends=np.concatenate((ends,[len(d)]))
    m=min(len(starts),len(ends))
    durs=[(starts[j], ends[j]-starts[j]) for j in range(m)]
    print(f"=== file {i}: {m} ON runs")
    print(" ON durations (ms):", " ".join(f"{(l/sr*1000):.1f}" for s,l in durs))
    # gaps between on runs
    gaps=[]
    for j in range(m-1):
        gaps.append((starts[j+1]-ends[j])/sr*1000)
    print(" OFF gaps (ms):", " ".join(f"{g:.1f}" for g in gaps))
