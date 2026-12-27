from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('RGB')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames).astype(np.uint8)
print("shape", arr.shape)
# where do frames differ from frame 0?
diff = (arr != arr[0]).any(axis=(0, 3))
print("pixels differing from frame0:", int(diff.sum()), "of", 960 * 960)
ys, xs = np.where(diff)
if len(ys):
    print("bbox:", xs.min(), xs.max(), ys.min(), ys.max())
# per-frame number of changed pixels vs frame0
ch = (arr != arr[0]).any(axis=3).sum(axis=(1, 2))
print("changed per frame (first 20):", ch[:20].tolist())
print("changed per frame (max):", int(ch.max()), "argmax", int(ch.argmax()))
# Check unique colors across time at differing pixels
if len(ys):
    y, x = ys[0], xs[0]
    print("pixel", y, x, "values over time:", arr[:20, y, x, 0].tolist())
