import sys
from PIL import Image, ImageOps, ImageEnhance
try:
    from rapidocr_onnxruntime import RapidOCR
except Exception:
    from rapidocr import RapidOCR

ocr = RapidOCR()
p = sys.argv[1]
im = Image.open(p).convert('RGB')
out = set()
for scale in (2, 3, 4):
    for angle in (0, 90, 180, 270):
        im2 = im.rotate(angle, expand=True)
        im2 = ImageOps.autocontrast(im2.convert('L')).convert('RGB')
        im2 = im2.resize((im2.width * scale, im2.height * scale), Image.LANCZOS)
        im2 = ImageEnhance.Sharpness(im2).enhance(2.0)
        fn = f'/tmp/ch88_ocr_{scale}_{angle}.png'
        im2.save(fn)
        res = ocr(fn)
        if isinstance(res, tuple):
            res = res[0]
        if not res:
            continue
        for item in res:
            t = item[1]
            if t not in out:
                out.add(t)
                print(f"s{scale} a{angle} {float(item[2]):.2f}: {t}")
