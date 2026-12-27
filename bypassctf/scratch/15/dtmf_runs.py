import sys, numpy as np
from scipy.io import wavfile

path = sys.argv[1]
sr, x = wavfile.read(path)
sig = x.mean(axis=1)
N = len(sig)
LOW = [679.7, 751.0, 830.8, 917.9]
HIGH = [1181.0, 1303.1, 1442.2, 1592.3]
FREQS = LOW + HIGH

win = 240; hop = 20
freqs_idx = np.arange(win)
phs = [np.exp(-2j*np.pi*(f/sr)*freqs_idx)*np.hanning(win) for f in FREQS]
rms = []
vals = []
for st in range(0, N-win, hop):
    seg = sig[st:st+win]
    rms.append(np.sqrt(np.mean(seg**2)))
    p = [abs(np.dot(seg, ph))**2 for ph in phs]
    li = int(np.argmax(p[:4])); hi = int(np.argmax(p[4:]))
    # confidence relative to total power in DTMF bins
    conf = (p[li]+p[4+hi]) / (sum(p)+1e-9)
    vals.append((li*4+hi if conf > 0.6 else -1, conf))
rms = np.array(rms)
vt = list(vals)
vals = np.array([v[0] for v in vt])
confs = np.array([v[1] for v in vt])

# find low-energy gaps (packet boundaries)
# compute threshold
thr = np.percentile(rms, 1) * 2
print("rms percentiles", np.percentile(rms, [0,0.1,0.5,1,2,5,50,99,100]))
lowmask = rms < 800
print("num low rms windows:", lowmask.sum())

# print RMS minima positions under 900
idx = np.where(lowmask)[0]
if len(idx):
    # group
    groups=[]; cur=[idx[0]]
    for i in idx[1:]:
        if i-cur[-1] <= 3: cur.append(i)
        else: groups.append(cur); cur=[i]
    groups.append(cur)
    print("gap groups (sample ranges):")
    for g in groups[:50]:
        print(f"  win {g[0]}..{g[-1]} samples {g[0]*hop}..{g[-1]*hop+win} len={g[-1]*hop+win-g[0]*hop}")

# Print symbol runs by compressing vals (stable, ignore -1)
print("\nfirst 120 windows classes:")
print(' '.join(f"{'--' if v<0 else '%X'%v}" for v in vals[:120]))
