from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('L')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames)
strip = arr[:, 128:392, 64:136]
print("strip shape", strip.shape)
chars = " .:-=+*#%@"
def dump(img):
    h, w = img.shape
    for y in range(0, h, 6):
        row = img[y:y+6].mean(axis=0)
        line = ''.join(chars[min(9, int(v / 25.6))] for v in row[::1])
        print(line)
for t in [0, 8, 9, 10, 11]:
    print("=== frame", t)
    dump(strip[t])
