from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('RGB')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames)
# strip
strip = arr[:, 128:392, 64:136, :]
print("strip", strip.shape)
Image.fromarray(strip[8]).resize((72 * 3, 264 * 3)).save('/home/thinh/ctf/bypassctf/scratch/ch65/strip8.png')
Image.fromarray(strip[128]).resize((72 * 3, 264 * 3)).save('/home/thinh/ctf/bypassctf/scratch/ch65/strip128.png')
# difference between frames in strip: where & how
base = strip[8].astype(np.int16)
for t in [9, 10, 20, 50, 100, 128]:
    d = np.abs(strip[t].astype(np.int16) - base).sum()
    print("t", t, "diff", int(d))
# per-row/col change pattern
d9 = np.abs(strip[9].astype(np.int16) - base).sum(axis=2)
print("rows changed:", np.where(d9.sum(axis=1) > 0)[0][:30])
print("cols changed:", np.where(d9.sum(axis=0) > 0)[0][:30])
Image.fromarray(np.clip(d9 * 20, 0, 255).astype(np.uint8)).resize((72 * 3, 264 * 3)).save('/home/thinh/ctf/bypassctf/scratch/ch65/strip_diff.png')
