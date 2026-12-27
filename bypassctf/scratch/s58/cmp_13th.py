from PIL import Image, ImageDraw
import numpy as np

a = Image.open('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg').convert('RGB')
b = Image.open('/tmp/ch58_commons/Head_of_a_Guardian_13thcentury_Japan.jpg').convert('RGB')
print("sizes", a.size, b.size)
# resize b to a size
b2 = b.resize(a.size)
print("direct corr", float(np.corrcoef(np.array(a).astype(float).ravel(), np.array(b2).astype(float).ravel())[0,1]))
H = 500
tiles = []
for lab, im in [('challenge', a), ('com13th', b)]:
    t = im.copy(); t.thumbnail((H, H))
    c = Image.new('RGB', (t.width, H + 20), 'white'); c.paste(t, (0, 20))
    ImageDraw.Draw(c).text((4, 2), lab, fill='red')
    tiles.append(c)
W = sum(t.width for t in tiles) + 10
out = Image.new('RGB', (W, H + 20), 'white')
x = 0
for t in tiles:
    out.paste(t, (x, 0)); x += t.width + 10
out.save('/tmp/ch58_com13th_cmp.png')
print(out.size)
