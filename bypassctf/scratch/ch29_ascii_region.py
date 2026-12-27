import sys
from PIL import Image
import numpy as np

x0, y0, x1, y1 = [int(v) for v in sys.argv[1:5]]
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 150
rows = int(sys.argv[6]) if len(sys.argv) > 6 else 60
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('L')
a = np.array(im.crop((x0, y0, x1, y1)))
chars = " .:-=+*#%@"
for r in range(rows):
    yy0 = int(r * a.shape[0] / rows); yy1 = int((r + 1) * a.shape[0] / rows)
    line = ""
    for c in range(cols):
        xx0 = int(c * a.shape[1] / cols); xx1 = int((c + 1) * a.shape[1] / cols)
        v = a[yy0:yy1, xx0:xx1].mean()
        line += chars[min(9, int((255 - v) / 255 * 10))]
    print(line)
