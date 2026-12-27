import wave, numpy as np, sys

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    print(f"===== file {i} =====")
    # sliding window: 2400 samples (100ms) step 600 (25ms)
    win=2400; step=600
    timeline=[]
    for s in range(0,len(d)-win,step):
        seg=d[s:s+win]*np.hanning(win)
        sp=np.abs(np.fft.rfft(seg, 16384))
        fr=np.fft.rfftfreq(16384,1/sr)
        k=np.argmax(sp[100:]) + 100
        rms=np.sqrt((d[s:s+win]**2).mean())
        # refine around peak
        timeline.append((round(fr[k],0), int(rms)))
    # print as compact: freq quintiles? show freq/rms pairs sampled
    for j in range(0,len(timeline),1):
        pass
    # summarize: count distinct freq clusters (rounded to 10Hz)
    freqs=np.array([t[0] for t in timeline]); rmsv=np.array([t[1] for t in timeline])
    uniq,counts=np.unique((freqs//10*10).astype(int), return_counts=True)
    print("freq histogram (top):", sorted([(int(u),int(c)) for u,c in zip(uniq,counts) if c>3], key=lambda x:-x[1])[:12])
    print("rms min/max/mean", rmsv.min(), rmsv.max(), int(rmsv.mean()))
    # print timeline compact as string of freq/100
    print("freq timeline (each = 25ms, value = peakHz/10):")
    line=""
    for f,r in timeline:
        line+=f"{int(f//10):03d} "
    print(line[:1200])
    print("rms timeline (/100):")
    print(" ".join(str(min(999,int(r//100))) for f,r in timeline)[:1200])
