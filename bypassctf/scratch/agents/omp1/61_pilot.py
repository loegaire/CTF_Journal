import wave, numpy as np, math

import json
meta=json.load(open("/home/thinh/ctf/bypassctf/scratch/agents/omp1/61_meta.json"))
reg=meta["register"]; SR=reg["sample_rate"]; SF=reg["symbol_frames"]; spp=reg["symbols_per_page"]
pages=reg["page_count"]
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
total_symbols=pages*spp
def decode_pages(start, npages=6):
    seg=z[start:start+npages*spp*SF]
    arr=seg.reshape(npages*spp, SF)
    ph=np.unwrap(np.angle(arr), axis=1)
    inst=ph[:,1:]-ph[:,:-1]
    nn=np.arange(SF-1,dtype=np.float64)
    bestsc=None; sym=None
    for a in range(16):
        for b in range(17):
            symv=a*17+b
            if symv>256: continue
            rate=2*math.pi*(700+320*a+250*b*nn/96)/SR
            e1=-((inst-rate[None,:])**2).sum(axis=1)
            e2=-((inst+rate[None,:])**2).sum(axis=1)
            sc=np.maximum(e1,e2)
            if sym is None: sym=np.zeros(len(inst),dtype=int); bestsc=sc.copy()
            m=sc>bestsc
            sym=np.where(m,symv,sym); bestsc=np.where(m,sc,bestsc)
    return sym.reshape(npages,spp)
# pilot is first symbol of each page; if aligned, col0 constant. Scan shifts:
for shift in range(-2,3):
    st=n-total_symbols*SF+shift*SF
    r=decode_pages(st, 6)
    print("shift",shift,"col0:",r[:,0],"col1:",r[:,1],"col2:",r[:,2])
