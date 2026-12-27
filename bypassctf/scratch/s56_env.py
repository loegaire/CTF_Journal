import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    # band energy via simple filters: demod 700Hz using quadrature
    n=np.arange(len(d))
    c=np.cos(2*np.pi*700*n/sr); s=np.sin(2*np.pi*700*n/sr)
    # lowpass with boxcar 48 samples (2ms)? actually envelope: abs of analytic signal lowpassed ~ 5ms
    env=np.sqrt((d*c)**2+(d*s)**2)
    k=480  # 20ms
    env_lp=np.convolve(env, np.ones(k)/k, mode='same')
    # HF energy: highpass mask = d - (band 700 removed approx) -> use FFT filter
    F=np.fft.rfft(d); fr=np.fft.rfftfreq(len(d),1/sr)
    Fhi=np.where(fr>2000,F,0); Fhi=np.where(fr<4500,Fhi,0)
    hf=np.fft.irfft(Fhi,len(d))
    hf_env=np.convolve(np.abs(hf), np.ones(480)/480, mode='same')
    # Sample at 10ms
    step=240
    e=env_lp[::step]; h=hf_env[::step]
    e=e/e.max(); h=h/h.max()
    # bursts: h>0.08
    on=h>0.08
    bursts=[]; inb=False
    for idx,v in enumerate(on):
        if v and not inb: st=idx; inb=True
        if not v and inb:
            if idx-st>=2: bursts.append((round(st*0.01,2), round(idx*0.01,2)))
            inb=False
    if inb: bursts.append((round(st*0.01,2), round(len(on)*0.01,2)))
    print(f"=== file {i}: HF bursts (>2kHz) count={len(bursts)}")
    print("  ", bursts[:40])
    # envelope string at 20ms sampling
    step2=480
    e2=env_lp[::step2]
    e2=(e2/e2.max()*9).astype(int)
    print("  700Hz env (20ms/char):", "".join(str(v) for v in e2))
    # silence gaps in 700 env (e2<=1)
    gaps=[]; inb=False
    for idx,v in enumerate(e2<=1):
        if v and not inb: st=idx; inb=True
        if not v and inb:
            if idx-st>=2: gaps.append((round(st*0.02,2), round(idx*0.02,2)))
            inb=False
    if inb: gaps.append((round(st*0.02,2), round(len(e2)*0.02,2)))
    print("  700 gaps:", gaps[:40])
