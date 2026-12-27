import wave, numpy as np, math
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
SR=24000; SF=96; spp=35; pages=980
total=pages*spp*SF
start=n-total
zz=z[start:start+total]
# try grids start+delta for delta 0..95: decode first 200 pages' slot0 and count ==256
def decode_slot0(start, npages=200):
    idx=np.arange(npages)*spp*SF
    # gather frames
    frames=np.stack([zz[start+i*SF:start+(i+1)*SF] for i in idx]) if False else None
    # vectorized: build index array
    ii=(idx[:,None]+np.arange(SF)[None,:])
    frames=zz[start:][ii] if False else zz[np.asarray(start)+ii]
    ph=np.unwrap(np.angle(frames),axis=1)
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
for delta in range(0,96,1):
    sym=decode_slot0(start+delta, 120)
    c0=sym[::spp]
    cnt=(c0==256).sum()
    if best is None or cnt>best[0]:
        best=(cnt,delta)
        print("delta",delta,"pilot==256:",cnt,"/120")
print("best:",best)
