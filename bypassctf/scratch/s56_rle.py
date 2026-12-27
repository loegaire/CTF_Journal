import wave, numpy as np

def load(fn):
    w=wave.open(fn); n=w.getnframes(); sr=w.getframerate()
    d=np.frombuffer(w.readframes(n),dtype=np.int16).astype(np.float64)
    return d, sr

for i in (1,2,3):
    d,sr=load(f"Transmission_0{i}.wav")
    n=np.arange(len(d))
    c=np.cos(2*np.pi*700*n/sr); s=np.sin(2*np.pi*700*n/sr)
    env=np.sqrt((d*c)**2+(d*s)**2)
    k=480
    env_lp=np.convolve(env, np.ones(k)/k, mode='same')
    e=env_lp/env_lp.max()
    # quantize to 3 levels
    q=np.where(e<0.15,0, np.where(e<0.65,1,2))
    # RLE at 1ms resolution (every 24 samples)
    q1=q[::24]
    runs=[]
    cur=q1[0]; start=0
    st=None
    for j in range(1,len(q1)):
        if q1[j]!=cur:
            runs.append((int(cur), j-start))
            cur=q1[j]; start=j
    runs.append((int(cur), len(q1)-start))
    print(f"=== file {i}: {len(runs)} runs (unit=1ms), levels 0/1/2 ===")
    print(" ".join(f"{v}:{l}" for v,l in runs))
