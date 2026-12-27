import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

# fine structure of HF bursts: STFT peak frequency per frame (10ms) for file 1 & 2
for i in (1,2):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=480; hop=120  # 20ms window, 5ms hop
    win=np.hanning(nfft)
    bins=np.fft.rfftfreq(nfft,1/sr)
    sel=bins>=1800
    ts=[]; peaks=[]; amps=[]
    for k in range(0, len(d)-nfft, hop):
        seg=d[k:k+nfft]*win
        sp=np.abs(np.fft.rfft(seg))[sel]
        if sp.max()<50: continue
        fr=bins[sel]
        # top 3 peaks
        idx=np.argsort(sp)[-3:][::-1]
        peaks.append((round(fr[idx[0]],0), round(fr[idx[1]],0), round(fr[idx[2]],0), int(sp[idx[0]])))
    print(f"=== file {i} frames with HF: {len(peaks)}")
    # print a compressed view: first 120 frames' top freq and amp
    for j in range(0, min(len(peaks), 160), 2):
        p=peaks[j]
        print(f"{j*5/1000:.2f}s f={p[0]:.0f} {p[1]:.0f} {p[2]:.0f} amp={p[3]}")
