import numpy as np, json, math, wave
SR=24000; SF=96; spp=35; pages=980
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
total_symbols=pages*spp
base=n-total_symbols*SF
def decode_col0(start, npages=60):
    seg=z[start:start+npages*spp*SF]
    if len(seg)<npages*spp*SF: return None
    arr=seg.reshape(npages*spp, SF)
    ph=np.unwrap(np.angle(arr), axis=1)
    inst=ph[:,1:]-ph[:,:-1]
    nn=np.arange(SF-1,dtype=np.float64)
    sym=np.zeros(len(inst),dtype=int); bestsc=np.full(len(inst),-1e18)
    for a in range(16):
        for b in range(17):
            symv=a*17+b
            if symv>256: continue
            rate=2*math.pi*(700+320*a+250*b*nn/96)/SR
            e1=-((inst-rate[None,:])**2).sum(axis=1)
            e2=-((inst+rate[None,:])**2).sum(axis=1)
            sc=np.maximum(e1,e2)
            m=sc>bestsc
            sym=np.where(m,symv,sym); bestsc=np.where(m,sc,bestsc)
    return sym
best=None
for shift in range(-4,5):
    sym=decode_col0(base+shift*SF, 60)
    if sym is None: continue
    c0=sym[::spp]
    cnt=(c0==256).sum()
    print("shift",shift,"pilot==256:",cnt,"/",60)
    if best is None or cnt>best[0]: best=(cnt,shift)
print("best:", best)
