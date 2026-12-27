from PIL import Image
import numpy as np
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s3cap.png').convert('L')
arr = np.array(im)
ink = arr < 128
colsum = ink.sum(axis=0)
print("cols with ink:", "".join("1" if c else "0" for c in colsum))
# find segments
segs = []
inb = False
for x, c in enumerate(colsum):
    if c > 0 and not inb:
        inb = True; st = x
    elif c == 0 and inb:
        inb = False; segs.append((st, x - 1))
if inb:
    segs.append((st, len(colsum) - 1))
print("segs:", segs)
for si, (a, b) in enumerate(segs):
    sub = arr[:, a:b + 1]
    rows = np.where(sub.min(axis=1) < 128)[0]
    print("=" * 10, "glyph", si, "x", a, b, "y", rows.min(), rows.max())
    for r in range(rows.min(), rows.max() + 1):
        print("".join("#" if v < 110 else ("+" if v < 190 else ".") for v in sub[r]))
