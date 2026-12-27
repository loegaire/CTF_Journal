import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=2048; win=np.hanning(nfft); hop=nfft//4
    nb=nfft//2+1
    acc=np.zeros(nb); cnt=0
    for k in range(0,len(d)-nfft,hop):
        acc+=np.abs(np.fft.rfft(d[k:k+nfft]*win))**2; cnt+=1
    P=10*np.log10(acc/cnt+1e-12)
    fr=np.fft.rfftfreq(nfft,1/sr)
    print(f"=== file {i}: PSD(dB) per 250Hz block:")
    line=[]
    for f0 in range(0,12000,250):
        m=fr[(fr>=f0)&(fr<f0+250)]
        if len(m): line.append(int(np.mean(P[(fr>=f0)&(fr<f0+250)])))
    print("  " + " ".join(f"{v:4d}" for v in line))
    # HF envelope smoothness: bandpass 2.5-8k, env at 5ms, look at std/mean and autocorr
    F=np.fft.rfft(d); frf=np.fft.rfftfreq(len(d),1/sr)
    hf=np.fft.irfft(np.where((frf>=2500)&(frf<=8000), F, 0), len(d))
    env=np.abs(hf)
    k=int(0.005*sr)  # 5ms
    e=np.convolve(env, np.ones(k)/k, mode='same')[::k]
    print("  HF env mean", round(e.mean(),1), "std", round(e.std(),1), "cv", round(e.std()/e.mean(),2))
    # normalized histogram shape
    qs=np.percentile(e,[5,25,50,75,95])
    print("  HF env percentiles:", [round(x,1) for x in qs])
    # modulation spectrum of envelope: sample at 200Hz (5ms) -> up to 100Hz
    ee=e-e.mean()
    sp=np.abs(np.fft.rfft(ee)); ff=np.fft.rfftfreq(len(ee), 0.005)
    idx=np.argsort(sp)[-8:][::-1]
    print("  HF env mod-spectrum peaks (Hz):", [(round(ff[j],1), int(sp[j])) for j in idx])
