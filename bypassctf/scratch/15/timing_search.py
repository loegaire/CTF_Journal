import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1)
N = len(sig)
LOW = [697*8000/8200, 770*8000/8200, 852*8000/8200, 941*8000/8200]
HIGH = [1209*8000/8200, 1336*8000/8200, 1477*8000/8200, 1633*8000/8200]
FREQS = np.array(LOW+HIGH)
# precompute unit templates for a given inner block length
def score_blocks(o, L, inner_frac=0.6):
    inner = int(L*inner_frac)
    pad = (L-inner)//2
    n = inner
    w = np.hanning(n)
    E = np.exp(-2j*np.pi*np.outer(FREQS, np.arange(n))/sr)  # 8 x n
    tot = 0.0; cnt = 0; good=0
    for st in range(o+pad, N-inner-pad+1, L):
        seg = sig[st-pad:st-pad+inner] if False else sig[st:st+inner]
        p = np.abs(E @ (seg*w))**2
        li=int(np.argmax(p[:4])); hi=int(np.argmax(p[4:]))
        conf=(p[li]+p[4+hi])/(p.sum()+1e-9)
        tot += conf; cnt += 1
        if conf > 0.8: good += 1
    return tot/max(cnt,1), good/max(cnt,1), cnt

best=[]
for L in range(560, 661, 1):
    for o in range(100, min(100+L, 360), 2):
        s,q,c = score_blocks(o, L)
        best.append((s,q,L,o,c))
best.sort(reverse=True)
print("top 20 by mean conf:")
for b in best[:20]: print(f"conf={b[0]:.4f} good={b[1]:.3f} L={b[2]} off={b[3]} blocks={b[4]}")
print("\ntop by good fraction:")
best.sort(key=lambda t:(t[1], t[0]), reverse=True)
for b in best[:20]: print(f"conf={b[0]:.4f} good={b[1]:.3f} L={b[2]} off={b[3]} blocks={b[4]}")
