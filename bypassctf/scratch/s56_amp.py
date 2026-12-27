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
    base=np.fft.ifft(np.where(np.abs(fr)<200, F, 0))
    amp=np.abs(base)
    med=np.median(amp[amp>100]); th=med*0.5
    on=amp>th
    ch=np.diff(on.astype(int)); starts=np.where(ch==1)[0]+1; ends=np.where(ch==-1)[0]+1
    if on[0]: starts=np.concatenate(([0],starts))
    if on[-1]: ends=np.concatenate((ends,[len(d)]))
    m=min(len(starts),len(ends))
    vals=[]
    for j in range(m):
        s,e=starts[j],ends[j]
        if e-s < int(0.05*sr): continue
        inner=amp[s+int(0.02*sr):e-int(0.02*sr)]
        vals.append(round(float(inner.mean()),0))
    print(f"=== file {i}: per-symbol inner amplitude ({len(vals)}):")
    print(" ".join(str(int(v)) for v in vals))
    print("  mean", round(np.mean(vals),1), "std", round(np.std(vals),1))
    # differences from mean
    print("  dev:", " ".join(str(int(v-np.mean(vals))) for v in vals))
