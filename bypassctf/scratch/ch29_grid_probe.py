from PIL import Image
import numpy as np

im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('L')
a = np.array(im)
ink = (a < 128).astype(int)
# left area rows profile
left = ink[:, 0:1000]
rowsum = left.sum(axis=1)
# find row bands
bands = []
inb = False
for y, v in enumerate(rowsum):
    if v > 50 and not inb:
        inb = True; st = y
    elif v <= 50 and inb:
        inb = False; bands.append((st, y - 1))
if inb: bands.append((st, len(rowsum) - 1))
print("row bands (first 40):")
print(bands[:40])
print("count", len(bands))
# column profile within first band
if bands:
    y0, y1 = bands[0]
    colsum = left[y0:y1 + 1].sum(axis=0)
    cb = []
    inb = False
    for x, v in enumerate(colsum):
        if v > 0 and not inb:
            inb = True; st = x
        elif v == 0 and inb:
            inb = False; cb.append((st, x - 1))
    if inb: cb.append((st, len(colsum) - 1))
    print("col bands first row:", cb[:30])
    print("ncols:", len(cb))
