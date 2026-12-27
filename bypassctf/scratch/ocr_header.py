from PIL import Image
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
crop = im.crop((0, 30, 1910, 130))
crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
crop.save('/home/thinh/ctf/bypassctf/scratch/jp_header.png')
res, _ = ocr('/home/thinh/ctf/bypassctf/scratch/jp_header.png')
for box, txt, conf in (res or []):
    print(round(min(p[0] for p in box) / 2), round(min(p[1] for p in box) / 2 + 30), repr(txt), round(float(conf), 2))
