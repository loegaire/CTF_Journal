from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('RGB')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames).astype(np.int16)
med = np.median(arr, axis=0)
dev = np.abs(arr - med).sum(axis=(1, 2, 3))
print("deviation from median per frame:")
print(dev.astype(int).tolist())
order = np.argsort(-dev)[:15]
print("top frames:", order.tolist())
# save the top deviating frame
for i in order[:3]:
    Image.fromarray(arr[i].astype(np.uint8)).save(f'/home/thinh/ctf/bypassctf/scratch/ch65/top_{i}.png')
    print("saved top", i)
