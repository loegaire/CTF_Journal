import numpy as np, wave
from PIL import Image

wav = "/home/thinh/ctf/bypassctf/scratch/ch5_menu.wav"
w = wave.open(wav, 'rb')
sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
w.close()

nfft = 1024
hop = 512
win = np.hanning(nfft)
frames = []
for i in range(0, len(x) - nfft, hop):
    frames.append(np.abs(np.fft.rfft(x[i:i + nfft] * win)))
S = np.array(frames).T
freqs = np.fft.rfftfreq(nfft, 1 / sr)
print("S", S.shape, "fmax", freqs[-1])

# Check high bands energy anomaly over time: mean energy per 1kHz band vs the median
bands = [(0, 2000), (2000, 4000), (4000, 6000), (6000, 8000), (8000, 10000), (10000, 12000), (12000, 14000), (14000, 16000), (16000, 18000), (18000, 20000), (20000, 22000)]
for lo, hi in bands:
    sel = (freqs >= lo) & (freqs < hi)
    e = S[sel].mean(axis=0)
    print(f"band {lo:5d}-{hi:5d}: mean {20*np.log10(e.mean()+1e-9):6.1f} dB  max {20*np.log10(e.max()+1e-9):6.1f} dB  min {20*np.log10(e.min()+1e-9):6.1f}")
