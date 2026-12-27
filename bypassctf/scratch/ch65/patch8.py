from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('RGB')).astype(np.float32) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames)
reg = arr[:, 300:476, 64:640]
base = reg[0]
for t in range(1, 9):
    d = np.abs(reg[t] - reg[t-1]).sum(axis=2)
    ys, xs = np.where(d > 20)
    if len(xs):
        print(t, "changed", len(xs), "bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max(),
              "centroid", round(float(xs.mean()), 1), round(float(ys.mean()), 1))
    else:
        print(t, "no strong change; max", d.max())
