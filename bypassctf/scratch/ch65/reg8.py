from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('RGB')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames)
reg = arr[:, 300:476, 64:640]
print("reg", reg.shape)
# difference among the 8 frames
for t in range(1, 9):
    d = np.abs(reg[t].astype(int) - reg[t-1].astype(int)).sum()
    print(t, "diff from prev", int(d))
# save montage of frames 0..8 in reg
tiles = [Image.fromarray(reg[t]) for t in [0, 1, 2, 3, 4, 8]]
w, h = tiles[0].size
out = Image.new('RGB', (w, h * len(tiles)))
for i, t in enumerate(tiles):
    out.paste(t, (0, i * h))
out.save('/tmp/ch65_reg8.png')
print("saved", out.size)
