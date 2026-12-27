import subprocess, numpy as np, wave
from PIL import Image
import sys

src = "/home/thinh/ctf/bypassctf/artifacts/bypass-menu.mp3"
wav = "/home/thinh/ctf/bypassctf/scratch/ch5_menu.wav"
subprocess.run(["ffmpeg", "-y", "-i", src, "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", wav],
               capture_output=True)
w = wave.open(wav, 'rb')
sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)
w.close()
print("sr", sr, "dur", len(x) / sr)
# STFT
nfft = 4096
hop = nfft // 4
win = np.hanning(nfft)
frames = []
for i in range(0, len(x) - nfft, hop):
    seg = x[i:i + nfft] * win
    sp = np.abs(np.fft.rfft(seg))
    frames.append(sp)
S = np.array(frames).T  # freq x time
freqs = np.fft.rfftfreq(nfft, 1 / sr)
print("S shape", S.shape)
# full spectrogram in log mag
L = 20 * np.log10(S + 1e-9)
L = np.clip((L - L.max() + 80) / 80, 0, 1)
img = (L[::-1] * 255).astype(np.uint8)
im = Image.fromarray(img)
im = im.resize((1800, 900))
im.save("/home/thinh/ctf/bypassctf/scratch/ch5_spec_full.png")
# high band 8-22k
hi = S[(freqs > 8000) & (freqs < 22050), :]
Lh = 20 * np.log10(hi + 1e-9)
Lh = np.clip((Lh - Lh.max() + 70) / 70, 0, 1)
image = Image.fromarray((Lh[::-1] * 255).astype(np.uint8)).resize((1800, 900))
image.save("/home/thinh/ctf/bypassctf/scratch/ch5_spec_hi.png")
print("saved")
