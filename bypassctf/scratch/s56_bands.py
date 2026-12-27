import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

BANDS=[(2250,3250),(3250,4250),(4250,5250),(5250,6250),(6250,7250),(7250,8250)]
for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    F=np.fft.rfft(d); fr=np.fft.rfftfreq(len(d),1/sr)
    print(f"=== file {i}: band energies timeline (1 = on), 20ms steps")
    streams=[]
    for (a,b) in BANDS:
        band=np.fft.irfft(np.where((fr>=a)&(fr<b), F, 0), len(d))
        k=int(0.02*sr)
        e=np.sqrt(np.convolve(band**2, np.ones(k)/k, mode='same'))[::k]
        on=e>np.percentile(e,50)*1.5
        streams.append(on.astype(int))
    # print compact: each 20ms step as digit per band? print per band string of bits aggregated 40ms
    n=min(len(s) for s in streams)
    for bi,(a,b) in enumerate(BANDS):
        s=streams[bi][:n]
        # downsample by majority in blocks of 2 (40ms)
        agg=[1 if s[j]+s[j+1]>=1 else 0 for j in range(0,len(s)-1,2)]
        print(f"  {a:4d}-{b:4d}: " + "".join(str(x) for x in agg))
