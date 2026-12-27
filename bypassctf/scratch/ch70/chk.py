from PIL import Image
import numpy as np, sys

p = '/home/thinh/ctf/bypassctf/artifacts/ch70/you_cant_find.png'
im = Image.open(p)
a = np.array(im)
print("shape", a.shape)
for i, c in enumerate("RGBA"):
    ch = a[..., i]
    print(c, "min", ch.min(), "max", ch.max(), "mean", float(ch.mean()), "nonzero%", float((ch != 0).mean() * 100))
# check alpha variance
al = a[..., 3]
vals, counts = np.unique(al, return_counts=True)
print("alpha unique:", list(zip(vals.tolist()[:10], counts.tolist()[:10])), "n=", len(vals))

# lsb analysis of RGB
for i, c in enumerate("RGB"):
    lsb = a[..., i] & 1
    print(c, "lsb mean", float(lsb.mean()))
