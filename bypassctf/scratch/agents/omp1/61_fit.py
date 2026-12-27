# My a_est/b_est from the quadratic fit had big errors (a_est -50..45). The model:
# phi[n+1]-phi[n]=2*pi*(700+320a+250b*n/96)/24000 — note n INSIDE: it's a chirp.
# phi[n] = phi0 + 2pi/24000 * (700+320a)*n + 2pi/24000 * 250b * n(n-1)/2/96
# Quadratic coeff c2 = pi*250b/(96*24000)... let me recompute: second difference of phi
# per sample: phi[n+2]-2phi[n+1]+phi[n] = 2pi*250b/96/24000 * [(n+1)-n]... wait
# phi[n] = phi0 + w0*n + wq*n(n-1)/2, wq=2pi*250b/(96*24000)
# second diff = wq. So d2 = wq = 2pi*250b/(96*24000) => b = d2*96*24000/(2pi*250). That's
# what I used. But unwrapped phase noise may break d2 estimate. Better: use the KNOWN
# basis functions and do exhaustive correlation per frame with BOTH orientations — that's
# what solve61b did (scoring by inst-freq LSQ). The issue: which sample index does 'n'
# refer to (0..95)? dphi between n and n+1 uses n. I used nn=0..94 => dphi[n]=rate[n].
# OK. But maybe the phase increments use n from 1..96? Test both.
# Also 'quadrature wiring may invert orientation for a whole page': inversion = conjugate
# => dphi negated. Handled.
# Let me sanity check ONE frame: take frame 0 (should be pilot symbol 256 => a=15,b=1)
# and print its inst-freq fit residuals for all (a,b) to find the best:
import wave, numpy as np, math
w=wave.open("/home/thinh/ctf/bypassctf/artifacts/files/61_Mercys_Last_Resonance.wav")
n=w.getnframes()
data=np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1,2)
z=data[:,0].astype(np.float64)+1j*data[:,1].astype(np.float64)
SR=24000; SF=96; spp=35; pages=980
total=pages*spp
start=n-total*SF
arr=z[start:start+total*SF].reshape(total,SF)
f0=arr[0]
ph=np.unwrap(np.angle(f0))
inst=ph[1:]-ph[:-1]
nn=np.arange(SF-1)
best=[]
for a in range(16):
    for b in range(17):
        sv=a*17+b
        if sv>256: continue
        rate=2*math.pi*(700+320*a+250*b*nn/96)/SR
        r1=np.sum((inst-rate)**2)
        r2=np.sum((inst+rate)**2)
        best.append((min(r1,r2), sv, r1<r2))
best.sort()
print("frame0 top5 (resid, symbol, inverted):", best[:5])
# print inst head
print("inst head:", inst[:8])
