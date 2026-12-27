# The symbol value 256 (a=15,b=1) appears 1280 times ≈ 980 + 300 — close to once per page
# plus noise. So the pilot IS somewhere near each page but my page boundary is off by a
# few frames. Find the offset that maximizes pilot==256 at slot 0:
import wave, numpy as np, math
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
SR=24000; SF=96; spp=35; pages=980
total_symbols=pages*spp
base=n-total_symbols*SF
def decode_sym_col0(start, npages=200):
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
for off in range(-8,9):
    sym=decode_sym_col0(base+off, 200)
    if sym is None: continue
    c0=sym[::spp]
    cnt=(c0==256).sum()
    if best is None or cnt>best[0]: best=(cnt,off)
    print("offset",off,"pilot==256:",cnt,"/200")
print("best:", best)
