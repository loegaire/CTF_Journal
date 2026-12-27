from PIL import Image, ImageSequence
import numpy as np, struct

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('L')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames)
strip = arr[:, 128:392, 64:136].astype(np.float32)
med = np.median(strip, axis=0)
# find pixels that change most across time
std = strip.std(axis=0)
print("std max", float(std.max()), "mean", float(std.mean()))
ys, xs = np.where(std > 1.0)
print("pixels with std>1:", len(ys))
if len(ys):
    print("bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max())
# per frame: centroid of (frame - median) weighted
for t in range(9, 20):
    d = strip[t] - med
    w = np.abs(d)
    tot = w.sum()
    if tot > 0:
        yy = (w.sum(axis=1) * np.arange(w.shape[0])).sum() / tot
        xx = (w.sum(axis=0) * np.arange(w.shape[1])).sum() / tot
        print(t, "tot", round(float(tot)), "centroid", round(float(xx), 1), round(float(yy), 1))
