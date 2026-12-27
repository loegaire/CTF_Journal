import wave, numpy as np, re
MORSE={'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z'}

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    # band energy 2200-4500 Hz via FFT filter envelope
    F=np.fft.rfft(d); fr=np.fft.rfftfreq(len(d),1/sr)
    Fh=np.where((fr>=2200)&(fr<=4500), F, 0)
    h=np.fft.irfft(Fh, len(d))
    env=np.abs(h)
    k=240  # 10ms
    e=np.convolve(env, np.ones(k)/k, mode='same')
    e=e/e.max()
    on=e>0.12
    # RLE at 5ms
    q=on[::120]
    runs=[]; cur=bool(q[0]); st=0
    for j in range(1,len(q)):
        if bool(q[j])!=cur:
            runs.append((int(cur), (j-st)*5)); cur=bool(q[j]); st=j
    runs.append((int(cur), (len(q)-st)*5))
    print(f"=== file {i} HF-band runs (ms) n={len(runs)}")
    print(" ".join(f"{v}:{l}" for v,l in runs)[:1500])
    # Morse decode: on-runs as symbols, off-runs as gaps; unit ~?
    toks=[]; gaps=[]
    ons=[l for v,l in runs if v==1]
    offs=[l for v,l in runs if v==0]
    print("on durations (sorted sample):", sorted(ons)[:10], "...", sorted(ons)[-10:])
    print("off durations (sorted sample):", sorted(offs)[:10], "...", sorted(offs)[-10:])
