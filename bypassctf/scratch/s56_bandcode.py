import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

BANDS=[(2200,3200),(3200,4200),(4200,5200),(5200,6200),(6200,7200),(7200,8200)]
for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    F=np.fft.rfft(d); fr=np.fft.rfftfreq(len(d),1/sr)
    k=int(0.02*sr); nwin=len(d)//k
    act=np.zeros((nwin,6),dtype=int)
    for bi,(a,b) in enumerate(BANDS):
        band=np.fft.irfft(np.where((fr>=a)&(fr<b), F, 0), len(d))
        e=np.sqrt(np.convolve(band*band, np.ones(k)/k, mode='same'))[::k][:nwin]
        # threshold relative to band's own max
        th=np.percentile(e,30)*2
        act[:,bi]=(e>th).astype(int)
    # build code per window as string of 0/1 6 bits
    codes=["".join(str(v) for v in act[j]) for j in range(nwin)]
    # collapse runs
    runs=[]; cur=codes[0]; ln=1
    for c in codes[1:]:
        if c==cur: ln+=1
        else: runs.append((cur,ln)); cur=c; ln=1
    runs.append((cur,ln))
    print(f"=== file {i}: {len(runs)} state runs (20ms units)")
    print("  distinct codes:", sorted(set(c for c,_ in runs)))
    print("  sequence:", " ".join(f"{c}x{ln}" for c,ln in runs[:120]))
