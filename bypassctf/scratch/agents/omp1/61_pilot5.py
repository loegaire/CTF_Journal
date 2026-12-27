import wave, numpy as np, math
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
SR=24000; SF=96; spp=35; pages=980
total_symbols=pages*spp
# hypothesis A: pilot 256 frames then symbols; data region = last 256+34300*96 frames
startA=n-(256+total_symbols*SF)
# hypothesis B: symbols end exactly at end of file; startB=n-total*SF (previous)
for tag,start in (("A pilot+sym", startA), ("B sym-only", n-total_symbols*SF)):
    seg=z[start+ (256 if tag.startswith("A") else 0):][:total_symbols*SF]
    if len(seg)<total_symbols*SF:
        print(tag,"insufficient"); continue
    arr=seg.reshape(total_symbols, SF)
    # decode col0 of first 60 pages
    ph=np.unwrap(np.angle(arr[:60*spp]), axis=1)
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
    sym=sym.reshape(60,spp)
    c0=sym[:,0]
    print(tag, "col0==256:", (c0==256).sum(), "/60; col0 head:", c0[:8])
