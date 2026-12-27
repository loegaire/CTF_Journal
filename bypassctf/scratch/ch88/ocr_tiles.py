import sys
from PIL import Image
try:
    from rapidocr_onnxruntime import RapidOCR
except Exception:
    from rapidocr import RapidOCR
ocr = RapidOCR()
p = sys.argv[1]
im = Image.open(p).convert('RGB')
w, h = im.size
print("size", im.size)
for i in range(3):
    for j in range(3):
        box = (int(i * w / 3), int(j * h / 3), int((i + 1) * w / 3), int((j + 1) * h / 3))
        c = im.crop(box)
        c = c.resize((c.width * 3, c.height * 3))
        fn = f'/tmp/tile_{i}_{j}.png'
        c.save(fn)
        res = ocr(fn)
        if isinstance(res, tuple):
            res = res[0]
        if res:
            for item in res:
                txt = item[1]
                conf = item[2] if len(item) > 2 else 0
                print(f"tile {i},{j} conf={float(conf):.2f}: {txt}")
