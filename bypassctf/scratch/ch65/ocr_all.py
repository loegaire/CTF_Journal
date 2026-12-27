from PIL import Image, ImageOps
try:
    from rapidocr_onnxruntime import RapidOCR
except Exception:
    from rapidocr import RapidOCR
ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/scratch/ch65/median.png').convert('RGB')
w, h = im.size
print(im.size)
for scale in (0.5, 1, 2):
    for ang in (0, 90, 180, 270):
        x = im.rotate(ang, expand=True)
        x = x.resize((int(x.width * scale), int(x.height * scale)))
        fn = f'/tmp/med_{scale}_{ang}.png'
        x.save(fn)
        res = ocr(fn)
        if isinstance(res, tuple): res = res[0]
        if res:
            for item in res:
                print(scale, ang, round(float(item[2]), 2), item[1])
# tile crops
for i in range(2):
    for j in range(2):
        c = im.crop((i * w // 2, j * h // 2, (i + 1) * w // 2, (j + 1) * h // 2))
        c = c.resize((c.width * 2, c.height * 2))
        fn = f'/tmp/med_tile_{i}_{j}.png'
        c.save(fn)
        res = ocr(fn)
        if isinstance(res, tuple): res = res[0]
        if res:
            for item in res:
                print("tile", i, j, round(float(item[2]), 2), item[1])
