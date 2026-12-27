import sys
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
W, H = im.size
T = 640
STEP = 560
out = []
for y0 in range(0, H, STEP):
    for x0 in range(0, W, STEP):
        tile = im.crop((x0, y0, min(W, x0 + T), min(H, y0 + T)))
        tw, th = tile.size
        tile2 = tile.resize((tw * 2, th * 2), Image.LANCZOS)
        p = f'/home/thinh/ctf/bypassctf/scratch/jp_tile_{x0}_{y0}.png'
        tile2.save(p)
        res, _ = ocr(p)
        if res:
            for box, txt, conf in res:
                xs = [q[0] for q in box]; ys = [q[1] for q in box]
                out.append((int(x0 + min(xs) / 2), int(y0 + min(ys) / 2), txt, round(float(conf), 2)))
        print("tile", x0, y0, "items", len(res) if res else 0, file=sys.stderr)
out.sort(key=lambda t: (t[1] // 20, t[0]))
with open('/home/thinh/ctf/bypassctf/scratch/jp_ocr_all.txt', 'w') as f:
    for x, y, t, c in out:
        f.write(f"x={x:4d} y={y:4d} {t!r} {c}\n")
print("total", len(out))
