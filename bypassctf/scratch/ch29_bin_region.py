import sys
from PIL import Image
import numpy as np

x0, y0, x1, y1 = [int(v) for v in sys.argv[1:5]]
thr = int(sys.argv[5]) if len(sys.argv) > 5 else 128
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('L')
a = np.array(im.crop((x0, y0, x1, y1)))
for r in range(a.shape[0]):
    print("".join("#" if v < thr else " " for v in a[r]))
