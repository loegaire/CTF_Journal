import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
M = x.mean(axis=1)
n = len(M)
# STFT scan: window 400, hop 100
win, hop = 400, 100
freqs = np.fft.rfftfreq(8192, 1/sr)
lows = []
highs = []
rows = []
for start in range(0, n-win, hop):
    seg = M[start:start+win]*np.hanning(win)
    sp = np.abs(np.fft.rfft(seg, 8192))
    lo_mask = (freqs>550)&(freqs<1050)
    hi_mask = (freqs>1050)&(freqs<1800)
    li = np.argmax(sp*lo_mask); hi = np.argmax(sp*hi_mask)
    lows.append(freqs[li]); highs.append(freqs[hi])
    rows.append((start, freqs[li], sp[li], freqs[hi], sp[hi]))

lows=np.array(lows); highs=np.array(highs)
# cluster frequencies
def cluster(vals, tol=8):
    v = np.sort(vals); groups=[]; cur=[v[0]]
    for a in v[1:]:
        if a-cur[-1] <= tol: cur.append(a)
        else: groups.append(cur); cur=[a]
    groups.append(cur)
    return [(round(float(np.mean(g)),1), len(g), round(float(np.min(g)),1), round(float(np.max(g)),1)) for g in groups]
print("LOW clusters:", cluster(lows))
print("HIGH clusters:", cluster(highs))

# Print first 60 windows
print("\nfirst 60 windows (start, lowf, lowmag, highf, highmag):")
for r in rows[:60]:
    print(f"{r[0]:6d} L={r[1]:7.1f} ({r[2]:9.0f})  H={r[3]:7.1f} ({r[4]:9.0f})")
