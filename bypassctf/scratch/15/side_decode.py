import sys, numpy as np, json
from scipy.io import wavfile

path=sys.argv[1]
sr, x = wavfile.read(path)
L=x[:,0].astype(np.float64); R=x[:,1].astype(np.float64)
sig=(L-R)/2
N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200
freqs=np.fft.rfftfreq(65536,1/sr)

def raw_class(c, half=240):
    a=max(0,c-half); b=min(N,c+half)
    seg=sig[a:b]
    sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),65536))
    ml=(freqs>550)&(freqs<1050); mh=(freqs>1050)&(freqs<1800)
    il=np.argmax(sp*ml); ih=np.argmax(sp*mh)
    return int(np.argmin(np.abs(FREQS[:4]-freqs[il])))*4 + int(np.argmin(np.abs(FREQS[4:]-freqs[ih])))

# Pilot raw classes
pilot_raw=[raw_class(240+k*615+307) for k in range(16)]
print("pilot raw:", ''.join('%X'%v for v in pilot_raw), "distinct", len(set(pilot_raw)))
map_raw_to_val={r:i for i,r in enumerate(pilot_raw)}
print("mapping raw->value:", {('%X'%k):'%X'%v for k,v in map_raw_to_val.items()})

# bursts from side
runs=[(217,10099),(10429,64231),(64667,118349),(118754,172434),(172766,226446),(226804,258959),(259356,313155),(313586,367267),(367620,421422)]
# For each data burst, try (phase, n) matching length; estimate b0 via search
specs=[('L',97),('S',97),('S',97),('S',97),('L',58),('L',97),('S',97),('L',97)]
# actually determine phase/n from burst lengths like before
for i,(es,ee) in enumerate(runs[1:], start=1):
    Lb=ee-es
    cands=[]
    for startL in (True,False):
        for n in (97,58,96,59):
            tot=(n//2)*1107 + (0 if n%2==0 else (615 if startL else 492))
            if abs(tot-(Lb-25))<150: cands.append((startL,n,tot))
    print(f"\nburst {i} envlen={Lb} cands={cands}")
    if not cands: continue
    startL,n,tot=cands[0]
    # search b0 around es
    best=None
    for b0 in range(es-40, es+60):
        # score = mean of (top low + top high power)/(total power) at centers
        sc=0; cnt=0
        for k in range(n):
            if startL: off=(k//2)*1107+(307 if k%2==0 else 861)
            else: off=(k//2)*1107+(246 if k%2==0 else 615+307)
            c=b0+off
            if c+120>=N: break
            seg=sig[c-120:c+120]
            sp=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),8192))
            ff=np.fft.rfftfreq(8192,1/sr)
            ml=(ff>550)&(ff<1050); mh=(ff>1050)&(ff<1800)
            pm=(sp*ml).max()+(sp*mh).max(); totp=sp.sum()+1e-9
            sc += pm/totp; cnt+=1
        sc/=max(cnt,1)
        if best is None or sc>best[0]: best=(sc,b0)
    sc,b0=best
    vals=[]
    for k in range(n):
        if startL: off=(k//2)*1107+(307 if k%2==0 else 861)
        else: off=(k//2)*1107+(246 if k%2==0 else 615+307)
        rc=raw_class(b0+off)
        vals.append(map_raw_to_val.get(rc, -1))
    s=''.join('%X'%v if v>=0 else '?' for v in vals)
    print(f"  b0={b0} startL={startL} n={n} score={sc:.3f}")
    print(f"  values: {s}")
