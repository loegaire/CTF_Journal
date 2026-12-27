from PIL import Image, ImageSequence
import numpy as np

p = '/home/thinh/ctf/bypassctf/artifacts/ch65/The_Ladder_Tax.png'
im = Image.open(p)
frames = [np.array(f.convert('RGB')) for f in ImageSequence.Iterator(im)]
arr = np.stack(frames).astype(np.int16)
reg = arr[:, 128:476, 64:640, 0]  # 129 x 348 x 576
print("region", reg.shape)
# time series: mean per frame
ts = reg.mean(axis=(1, 2))
print("mean per frame:", np.round(ts, 2).tolist()[:40])
# frame-to-frame abs diff total
dd = np.abs(np.diff(reg, axis=0)).sum(axis=(1, 2))
print("difftotal per transition:", dd.astype(int).tolist()[:40])
# check a spatial average grid 4x4 across time
h, w = reg.shape[1:]
gh, gw = h // 4, w // 4
g = reg.reshape(129, 4, gh, 4, gw).mean(axis=(2, 4))
print("grid shape", g.shape)
for i in range(4):
    for j in range(4):
        s = g[:, i, j]
        print(f"cell {i},{j}: t0={s[0]:.1f} min={s.min():.1f} max={s.max():.1f}")
