from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('RGB')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames).astype(np.int16)
reg = arr[:, 128:476, 64:640, 0].astype(np.int16)
# per frame, compute deviation from median of that region
med = np.median(reg, axis=0)
print("median region range", med.min(), med.max())
for t in range(0, 12):
    d = np.abs(reg[t] - med)
    ys, xs = np.where(d > 1.5)
    if len(ys):
        print(t, "changed px", len(ys), "centroid", round(float(xs.mean()), 1), round(float(ys.mean()), 1),
              "bbox", int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max()))
    else:
        print(t, "no change")
# distribution of change magnitude per frame
for t in [0, 1, 2, 5, 8, 9, 50, 128]:
    d = np.abs(reg[t] - med)
    print("t", t, "max", int(d.max()), "count>0", int((d > 0).sum()), "count>2", int((d > 2).sum()))
