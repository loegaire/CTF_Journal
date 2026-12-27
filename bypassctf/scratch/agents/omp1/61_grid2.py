import numpy as np, math, wave
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
SR=24000; SF=96; spp=35; pages=980
total=pages*spp*SF
start=n-total
zz=z[start:]
def slot0_for(delta, npages=150):
    idx=(np.arange(npages)*spp*SF)[:,None]+np.arange(SF)[None,:]+delta
    frames=zz[idx]
    ph=np.unwrap(np.angle(frames),axis=1)
    inst=ph[:,1:]-ph[:,:-1]
    nn=np.arange(SF-1,dtype=np.float64)
    bestsc=np.full(npages,-1e18); sym=np.zeros(npages,dtype=int)
    for a in range(16):
        for b in range(17):
            sv=a*17+b
            if sv>256: continue
            rate=2*math.pi*(700+320*a+250*b*nn/96)/SR
            e1=-((inst-rate[None,:])**2).sum(axis=1)
            e2=-((inst+rate[None,:])**2).sum(axis=1)
            sc=np.maximum(e1,e2)
            m=sc>bestsc
            sym=np.where(m,sv,sym); bestsc=np.where(m,sc,bestsc)
    return sym
best=None
for delta in range(96):
    sym=slot0_for(delta,150)
    cnt=(sym==256).sum()
    if best is None or cnt>best[0]:
        best=(cnt,delta)
        print("delta",delta,"pilot==256:",cnt,"/150")
print("BEST:",best)
