import numpy as np, math, wave
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
SR=24000; SF=96; spp=35; pages=980
total=pages*spp*SF
start=n-total
zz=z[start:]
def decode_all(delta):
    sym_idx=np.arange(pages*spp)
    ii=sym_idx[:,None]*SF+np.arange(SF)[None,:]+delta
    ii=np.clip(ii,0,len(zz)-1)
    frames=zz[ii]
    ph=np.unwrap(np.angle(frames),axis=1)
    inst=ph[:,1:]-ph[:,:-1]
    nn=np.arange(SF-1,dtype=np.float64)
    bestsc=np.full(frames.shape[0],-1e18); sym=np.zeros(frames.shape[0],dtype=int)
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
    return sym.reshape(pages,spp)
for delta in (0,47,56,64,-49):
    sym=decode_all(delta)
    low=sym[:,1].astype(int); high=sym[:,2].astype(int)
    out=[]
    for name,pi in (("low+257h",low+257*high),("high+257l",high+257*low)):
        inr=[v for v in pi if 0<=v<pages]
        out.append(f"{name}: {len(inr)} in-range, {len(set(inr))} distinct")
    print(f"delta={delta}:", " | ".join(out))
