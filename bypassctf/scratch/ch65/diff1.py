from PIL import Image
import numpy as np

med = np.array(Image.open('/home/thinh/ctf/bypassctf/scratch/ch65/median.png'))
f1 = np.array(Image.open('/home/thinh/ctf/bypassctf/scratch/ch65/top_1.png'))
d = np.abs(f1.astype(int) - med.astype(int)).sum(axis=2)
print("diff stats: max", int(d.max()), "mean", round(float(d.mean()), 2))
ys, xs = np.where(d > 60)
print("strong diff pixels:", len(ys))
if len(ys):
    print("bbox", xs.min(), xs.max(), ys.min(), ys.max())
# amplified diff
amp = np.clip(d * 8, 0, 255).astype(np.uint8)
Image.fromarray(amp).save('/home/thinh/ctf/bypassctf/scratch/ch65/diff1.png')
