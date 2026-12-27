from PIL import Image
import numpy as np

def prep(im, size=(64, 64)):
    g = im.convert("L").resize(size)
    a = np.array(g, dtype=float)
    a -= a.mean()
    return a / (np.linalg.norm(a) + 1e-9)

chal = Image.open('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg')
com = Image.open('/home/thinh/ctf/bypassctf/scratch/s58/commons_guardian.jpg')
print("chal", chal.size, "commons", com.size)
# try resizing commons to challenge aspect maybe: compare center crops at same aspect
c = prep(chal)
# global corr with full commons resized
print("corr full:", float((c * prep(com)).sum()))
# crop commons to challenge aspect (243/304 = 0.799)
w, h = com.size
target = 243 / 304
# take center crop with width/height = target
nw = int(h * target)
if nw <= w:
    x0 = (w - nw) // 2
    cc = com.crop((x0, 0, x0 + nw, h))
else:
    nh = int(w / target)
    y0 = (h - nh) // 2
    cc = com.crop((0, y0, w, y0 + nh))
print("corr aspect-crop:", float((c * prep(cc)).sum()))
