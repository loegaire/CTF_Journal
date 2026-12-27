import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    nfft=8192; win=np.hanning(nfft); hop=nfft//2
    acc=None; cnt=0
    for k in range(0,len(d)-nfft,hop):
        sp=np.abs(np.fft.rfft(d[k:k+nfft]*win))**2
        acc=sp if acc is None else acc+sp; cnt+=1
    P=acc/cnt; fr=np.fft.rfftfreq(nfft,1/sr)
    Pdb=10*np.log10(P+1e-12)
    # local peak detection: peak if > neighbors within 20 bins and prominence
    med=np.median(Pdb)
    peaks=[]
    for j in range(5,len(Pdb)-5):
        if Pdb[j]==Pdb[j-5:j+6].max() and Pdb[j]>med+8:
            peaks.append((round(fr[j],1), round(Pdb[j],1)))
    # merge nearby peaks (within 20Hz keep strongest)
    peaks.sort()
    merged=[]
    for f,p in peaks:
        if merged and f-merged[-1][0]<25:
            if p>merged[-1][1]: merged[-1]=(f,p)
        else: merged.append((f,p))
    merged.sort(key=lambda x:-x[1])
    print(f"=== file {i}: median floor {med:.1f}dB; top peaks:")
    for f,p in merged[:25]:
        print(f"   {f:8.1f} Hz  {p:.1f} dB")
