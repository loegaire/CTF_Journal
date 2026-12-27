import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

def lowpass_fft(x, sr, fc):
    F=np.fft.rfft(x); fr=np.fft.rfftfreq(len(x),1/sr)
    F=np.where(fr<fc, F, 0)
    return np.fft.irfft(F, len(x))

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    n=np.arange(len(d))
    # complex baseband at 700Hz
    base=d*np.exp(-2j*np.pi*700*n/sr)
    base=lowpass_fft(base.real, sr, 60) + 1j*lowpass_fft(base.imag, sr, 60)
    amp=np.abs(base); ph=np.unwrap(np.angle(base))
    freq=np.gradient(ph)/(2*np.pi/sr)  # inst freq offset Hz
    # during active parts (amp>20)
    act=amp>20
    print(f"=== file {i}: active frac {act.mean():.3f}")
    print("  amp: mean", round(amp[act].mean(),1), "std", round(amp[act].std(),1), "min", round(amp[act].min(),1), "max", round(amp[act].max(),1))
    print("  freq offset: mean", round(freq[act].mean(),2), "std", round(freq[act].std(),2), "min", round(freq[act].min(),1), "max", round(freq[act].max(),1))
    # print amp timeline at 20ms during first 2s active
    step=int(0.02*sr)
    vals=[round(amp[k]) for k in range(0, min(len(d), sr*2), step)]
    print("  amp 20ms first 2s:", " ".join(map(str,vals)))
    # spectrum of amp modulation (on active samples, zero-meaned within active)
    a=amp.copy(); a[~act]=a[act].mean()
    a=a-a.mean()
    sp=np.abs(np.fft.rfft(a)); fr=np.fft.rfftfreq(len(a),1/sr)
    idx=np.argsort(sp)[-10:][::-1]
    print("  envelope spectrum peaks Hz:", [(round(fr[k],1), int(sp[k])) for k in idx[:8]])
    # FM: spectrum of freq during active
    f=freq.copy(); f[~act]=0
    spf=np.abs(np.fft.rfft(f)); idx=np.argsort(spf)[-10:][::-1]
    print("  inst-freq spectrum peaks Hz:", [(round(fr[k],1), int(spf[k])) for k in idx[:8]])
