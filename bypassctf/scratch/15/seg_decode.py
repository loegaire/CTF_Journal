import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1).astype(np.float64)
N = len(sig)
LOW = [697,770,852,941]; HIGH=[1209,1336,1477,1633]
FREQS = np.array(LOW+HIGH)*8000/8200

def goertzel(seg, freqs):
    n=len(seg); w=np.hanning(n)
    out=[]
    for f in freqs:
        ph=np.exp(-2j*np.pi*(f/sr)*np.arange(n))
        out.append(abs(np.dot(seg*w, ph))**2)
    out=np.array(out)
    li=int(np.argmax(out[:4])); hi=int(np.argmax(out[4:]))
    conf=(out[li]+out[4+hi])/(out.sum()+1e-9)
    return li*4+hi, conf

# Use phase-fold: detect all boundaries using a robust change metric based on heterodyne envelope crossings
# Simpler: from earlier, first 13 transitions ~615 apart. Let's decode 615-grid from estimated b0 using long-run sync search.
# Search b0 in 150..260 with L=615, decode all blocks using inner 300 samples, string, search DABCA1 & look at structure.
def decode_grid(b0, L, inner_frac=0.5):
    syms=[]; confs=[]; starts=[]
    inner=int(L*inner_frac); pad=(L-inner)//2
    st=b0+pad
    while st+inner <= N:
        v,c=goertzel(sig[st:st+inner], FREQS)
        syms.append(v); confs.append(c); starts.append(st-pad)
        st += L
    return syms, confs, starts

for b0 in range(150, 270, 5):
    syms, confs, starts = decode_grid(b0, 615)
    s=''.join('%X'%v for v in syms)
    cnt = s.count('DABCA1')
    print(f"b0={b0} n={len(syms)} meanconf={np.mean(confs):.3f} DABCA1_count={cnt} first40={s[:40]}")
