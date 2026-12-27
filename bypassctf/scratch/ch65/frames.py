from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('RGB')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames)
box = (64, 128, 640, 476)
x0, y0, x1, y1 = box
tiles = []
for i in [0, 1, 2, 9, 10, 20, 50, 128]:
    c = Image.fromarray(arr[i][y0:y1, x0:x1])
    c.save(f'/home/thinh/ctf/bypassctf/scratch/ch65/frame_{i}.png')
    print("saved", i, c.size)
# also unique values over time of a few pixels
print("values frame0..20 at (128,64):", arr[:21, 128, 64, 0].tolist())
# how many distinct frames (consecutive identical)?
d = (arr[1:] != arr[:-1]).any(axis=(1, 2, 3))
print("transitions:", int(d.sum()), "of", len(d))
