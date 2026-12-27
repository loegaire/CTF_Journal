from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('RGB')).astype(int) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames)
reg = arr[:, 300:476, 64:640]
d = np.abs(reg[1] - reg[0]).sum(axis=2)
print("max", d.max(), "mean", round(float(d.mean()), 1))
chars = " .:-=+*#%@"
h, w = d.shape
for y in range(0, h, 4):
    row = d[y:y+4].mean(axis=0)
    line = ''.join(chars[min(9, int(v / 40))] for v in row[::4])
    print(line[:150])
