from PIL import Image
import numpy as np

im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('L')
a = np.array(im)
H, W = a.shape
# ASCII art: 180 cols x 60 rows
cols, rows = 180, 60
out = []
chars = " .:-=+*#%@"
for r in range(rows):
    y0 = int(r * H / rows); y1 = int((r + 1) * H / rows)
    line = ""
    for c in range(cols):
        x0 = int(c * W / cols); x1 = int((c + 1) * W / cols)
        v = a[y0:y1, x0:x1].mean()
        line += chars[min(9, int((255 - v) / 255 * 10))]
    out.append(line)
print("\n".join(out))
