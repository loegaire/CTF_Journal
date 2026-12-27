from PIL import Image, ImageOps
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png').convert('L')
crop = im.crop((990, 880, 1910, 1150))
for sc in (4, 6):
    c2 = crop.resize((crop.width * sc, crop.height * sc), Image.LANCZOS)
    c2.save(f'/home/thinh/ctf/bypassctf/scratch/jp_legend_{sc}x.png')
    res, _ = ocr(f'/home/thinh/ctf/bypassctf/scratch/jp_legend_{sc}x.png')
    print("scale", sc, len(res or []))
    for box, txt, conf in sorted(res or [], key=lambda r: (min(q[1] for q in r[0]) // (sc * 12), min(q[0] for q in r[0]))):
        print("  ", round(min(q[0] for q in box) / sc + 990), round(min(q[1] for q in box) / sc + 1000), repr(txt), round(float(conf), 2))
