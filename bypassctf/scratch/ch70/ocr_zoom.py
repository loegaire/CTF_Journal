from PIL import Image, ImageOps, ImageEnhance
try:
    from rapidocr_onnxruntime import RapidOCR
except Exception:
    from rapidocr import RapidOCR
ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/artifacts/ch70/you_cant_find.png').convert('RGB')
w, h = im.size
print("size", im.size)
# 4x4 grid, 3x upscale, plus contrast variants
for i in range(4):
    for j in range(4):
        box = (i * w // 4, j * h // 4, (i + 1) * w // 4, (j + 1) * h // 4)
        c = im.crop(box)
        c = c.resize((c.width * 3, c.height * 3))
        c = ImageEnhance.Contrast(c).enhance(1.6)
        fn = f'/tmp/ch70_t{i}{j}.png'
        c.save(fn)
        res = ocr(fn)
        if isinstance(res, tuple):
            res = res[0]
        if res:
            for item in res:
                print(f"tile {i},{j} {float(item[2]):.2f}: {item[1]}")
