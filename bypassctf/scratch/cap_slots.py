from PIL import Image
import numpy as np
im = Image.open('/home/thinh/ctf/bypassctf/scratch/s3cap.png').convert('L')
arr = np.array(im)
h, w = arr.shape
n = 6
gw = w // n
for k in range(n):
    sub = arr[:, k * gw:(k + 1) * gw]
    print("=" * 20, "slot", k)
    for r in range(h):
        print("".join("#" if v < 110 else ("+" if v < 190 else ".") for v in sub[r]))
