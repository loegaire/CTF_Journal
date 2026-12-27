from PIL import Image
import numpy as np

im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('L')
crop = im.crop((1010, 1145, 1910, 1185))
a = np.array(crop)
print(a.shape)
# binarize and print ASCII at full resolution
for r in range(0, a.shape[0], 1):
    print("".join("#" if v < 128 else " " for v in a[r]))
