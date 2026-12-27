from PIL import Image
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
# plate A region
x0, y0, x1, y1 = 1010, 80, 1300, 400
crop = im.crop((x0, y0, x1, y1))
crop = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
crop.save('/home/thinh/ctf/bypassctf/scratch/jp_plateA_3x.png')
res, _ = ocr('/home/thinh/ctf/bypassctf/scratch/jp_plateA_3x.png')
for box, txt, conf in sorted(res or [], key=lambda r: (min(p[1] for p in r[0]), min(p[0] for p in r[0]))):
    print(round((min(p[0] for p in box)) / 3 + x0), round((min(p[1] for p in box)) / 3 + y0), repr(txt), round(float(conf), 2))
