import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64); N=len(sig)
LOW=[697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS=np.array(LOW+HIGH)*8000/8200

def goertzel_pow(seg):
    n=len(seg); w=np.hanning(n); tt=np.arange(n)
    E=np.exp(-2j*np.pi*np.outer(FREQS, tt)/sr)
    return np.abs(E @ (seg*w))**2

def decode_at(pos, half=120):
    a=max(0,pos-half); b=min(N,pos+half)
    p=goertzel_pow(sig[a:b]); li=int(np.argmax(p[:4])); hi=int(np.argmax(p[4:]))
    conf=(p[li]+p[4+hi])/(p.sum()+1e-12)
    return li*4+hi, conf

gaps_end = [10464, 64704, 118784, 172800, 226832, 259392, 313616, 367648]
burst_end = [64208, 118320, 172400, 226416, 258928, 313120, 367232, 421392]

# Burst 0 pilot: 16 symbols at b0=240, d=615
print("=== burst 0 (pilot) ===")
syms=[]; confs=[]
for k in range(16):
    c=240 + k*615 + 307
    v,cf=decode_at(c); syms.append('%X'%v); confs.append(cf)
print(''.join(syms), "minconf", round(min(confs),2))

# Data bursts: search b0 near gaps_end; model alternating L(615),S(492)
for bi, ge in enumerate(gaps_end):
    gs = burst_end[bi]
    L = gs - ge
    best=None
    for b0 in range(ge-150, ge+160):
        # try symbol counts
        for n,phaseL in [(97,True),(96,True),(97,False),(96,False),(58,True),(58,False),(57,True),(57,False),(59,True)]:
            tot = (n//2)*1107 + (0 if n%2==0 else (615 if phaseL else 492))
            if abs(tot - L) > 400: continue
            # check centers
            cfs=[]
            for k in range(n):
                if phaseL:
                    off = (k//2)*1107 + (307 if k%2==0 else 861)
                else:
                    off = (k//2)*1107 + (246 if k%2==0 else 615+307)
                p=b0+off
                if p-100<0 or p+100>N: cfs.append(0); continue
                _,cf=decode_at(p); cfs.append(cf)
            sc=np.mean(cfs)
            if best is None or sc>best[0]:
                best=(sc,b0,n,phaseL,tot)
    sc,b0,n,phaseL,tot=best
    print(f"\n=== burst {bi+1} [{ge}..{gs}] len={L} best b0={b0} n={n} phaseL={phaseL} meanconf={sc:.3f} model_len={tot} ===")
    syms=[]; confs=[]; pos=[]
    for k in range(n):
        if phaseL:
            off = (k//2)*1107 + (307 if k%2==0 else 861)
        else:
            off = (k//2)*1107 + (246 if k%2==0 else 615+307)
        v,cf=decode_at(b0+off); syms.append('%X'%v); confs.append(cf); pos.append(b0+off)
    print(''.join(syms))
    print("minconf", round(min(confs),2), "n_lowconf", sum(1 for c in confs if c<0.8), "end=", pos[-1]+ (307 if ((n-1)%2==0)==phaseL else 246))
