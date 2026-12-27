from PIL import Image
import numpy as np

im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('L')
a = np.array(im).astype(float)
print(a.shape, a.min(), a.max(), a.mean())
# ink = dark pixels
ink = (a < 128).astype(float)
# row profile in 16px bands
rows = ink.mean(axis=1)
for y0 in range(0, a.shape[0], 40):
    band = rows[y0:y0 + 40].mean()
    cols = ink[y0:y0 + 40].mean(axis=0)
    xs = np.where(cols > 0.05)[0]
    print(f"y {y0:4d}: ink {band:.3f} x-range {(int(xs.min()), int(xs.max())) if len(xs) else None}")
