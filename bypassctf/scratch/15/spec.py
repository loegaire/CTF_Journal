import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy import signal

path = sys.argv[1]
sr, x = wavfile.read(path)
L = x[:,0].astype(np.float64); R = x[:,1].astype(np.float64)
M = (L+R)/2; S = (L-R)/2

def save_spec(sig, name, nfft=2048, fmax=4000, title=""):
    f, t, Sxx = signal.spectrogram(sig, fs=sr, nperseg=nfft, noverlap=nfft*3//4, window='hann')
    Sdb = 10*np.log10(Sxx + 1e-12)
    fig, ax = plt.subplots(figsize=(20,6), dpi=100)
    im = ax.pcolormesh(t, f, Sdb, shading='auto', cmap='magma', vmin=np.percentile(Sdb,5), vmax=np.percentile(Sdb,99.5))
    ax.set_ylim(0, min(fmax, sr/2)); ax.set_xlabel('time (s)'); ax.set_ylabel('freq (Hz)'); ax.set_title(title)
    fig.colorbar(im, ax=ax, label='dB')
    fig.tight_layout(); fig.savefig(name); plt.close(fig)

save_spec(M, 'spec_mid_full.png', nfft=2048, title='Nocturne Relay mid full')
save_spec(L, 'spec_L_full.png', nfft=2048, title='Nocturne Relay L full')
save_spec(S, 'spec_side_full.png', nfft=2048, title='Nocturne Relay side (L-R)/2 full')

# zoom first 6 seconds
n6 = int(6*sr)
save_spec(M[:n6], 'spec_mid_first6s.png', nfft=512, title='mid first 6s')
save_spec(S[:n6], 'spec_side_first6s.png', nfft=512, title='side first 6s')

# DTMF grids
low = [697, 770, 852, 941]
high = [1209, 1336, 1477, 1633]
print("saved")
# quick scan: windows of 480 samples, hop 120, top peaks
def tone_at(seg, win=480):
    if len(seg) < win: return None
    w = seg[:win]*np.hanning(win)
    sp = np.abs(np.fft.rfft(w, 16384))
    fr = np.fft.rfftfreq(16384, 1/sr)
    # restrict 600-1700
    m = (fr>=600)&(fr<=1700)
    sp2 = sp.copy(); sp2[~m]=0
    idx = np.argsort(sp2)[-6:][::-1]
    return [(round(fr[i],1), round(sp2[i],1)) for i in idx]

print("peaks at start windows:")
for off in range(0, 3000, 300):
    print(off, tone_at(M[off:]))
