from PIL import Image
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
crop = im.crop((0, 1020, 1910, 1120))
crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
crop.save('/home/thinh/ctf/bypassctf/scratch/jp_bottom_2x.png')
res, _ = ocr('/home/thinh/ctf/bypassctf/scratch/jp_bottom_2x.png')
for box, txt, conf in sorted(res or [], key=lambda r: (min(p[1] for p in r[0]) // 15, min(p[0] for p in r[0]))):
    print(round(min(p[0] for p in box) / 2), round(min(p[1] for p in box) / 2 + 1020), repr(txt), round(float(conf), 2))
