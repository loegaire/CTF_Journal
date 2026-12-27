import sys
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
out = []
y0 = 90
for i in range(96):
    y = y0 + 10 * i
    crop = im.crop((30, y - 2, 1000, y + 9))
    crop = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
    p = f'/home/thinh/ctf/bypassctf/scratch/atlas_row.png'
    crop.save(p)
    res, _ = ocr(p)
    txt = ""
    if res:
        # concatenate all text fragments in x order
        items = sorted(res, key=lambda r: min(q[0] for q in r[0]))
        txt = "".join(t for _, t, c in items)
    print(i, len(txt), txt, flush=True)
    out.append(txt)
with open('/home/thinh/ctf/bypassctf/scratch/atlas_rows.txt', 'w') as f:
    f.write("\n".join(out) + "\n")
