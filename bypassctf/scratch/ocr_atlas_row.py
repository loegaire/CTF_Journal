from PIL import Image
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
row = im.crop((30, 88, 1000, 100))
row = row.resize((row.width * 3, row.height * 3), Image.LANCZOS)
row.save('/home/thinh/ctf/bypassctf/scratch/jp_row0.png')
res, _ = ocr('/home/thinh/ctf/bypassctf/scratch/jp_row0.png')
print("row0:", res)
# also try 2 rows at a time
row2 = im.crop((30, 88, 1000, 120))
row2 = row2.resize((row2.width * 3, row2.height * 3), Image.LANCZOS)
row2.save('/home/thinh/ctf/bypassctf/scratch/jp_row01.png')
res2, _ = ocr('/home/thinh/ctf/bypassctf/scratch/jp_row01.png')
print("row01:", [(t, round(float(c), 2)) for _, t, c in (res2 or [])])
