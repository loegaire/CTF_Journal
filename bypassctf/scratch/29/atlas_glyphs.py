from PIL import Image
import numpy as np
from collections import Counter, defaultdict

im = np.array(Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('RGB')).astype(int)
INK = np.array((22,35,40))
AX,AY,ACS,N = 35,90,10,96

def glyph(x0,y0):
    # glyph area rows 1..7, cols 1..8
    sub = im[y0+1:y0+8, x0+1:x0+9]  # 7 x 8
    d = np.abs(sub - INK).sum(axis=2)
    return (d <= 60).astype(np.uint8)

cnt = Counter()
for r in range(N):
    for c in range(N):
        g = glyph(AX+c*ACS, AY+r*ACS)
        cnt[g.tobytes()] += 1
print("unique glyph bitmaps:", len(cnt))
# Print each unique glyph with count and an id
items = sorted(cnt.items(), key=lambda kv:-kv[1])
for i,(kb,n) in enumerate(items):
    g = np.frombuffer(kb, dtype=np.uint8).reshape(7,8)
    print(f"--- id {i} count {n}")
    for row in g:
        print(''.join('#' if v else '.' for v in row))
