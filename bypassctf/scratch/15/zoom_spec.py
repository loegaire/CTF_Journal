import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy import signal

path = sys.argv[1]
a, b = int(sys.argv[2]), int(sys.argv[3])
out = sys.argv[4]
sr, x = wavfile.read(path)
sig = x.mean(axis=1)
seg = sig[a:b]
f, t, Sxx = signal.spectrogram(seg, fs=sr, nperseg=128, noverlap=120, window='hann', nfft=1024)
Sdb = 10*np.log10(Sxx+1e-12)
fig, ax = plt.subplots(figsize=(24,7), dpi=110)
ax.pcolormesh(t+a/sr, f, Sdb, shading='auto', cmap='magma', vmin=np.percentile(Sdb,20), vmax=np.percentile(Sdb,99.5))
ax.set_ylim(500,1800); ax.set_xlabel('time (s)'); ax.set_ylabel('Hz')
ax.set_title(f'zoom samples {a}..{b}')
fig.tight_layout(); fig.savefig(out); plt.close(fig)
print("saved", out)
