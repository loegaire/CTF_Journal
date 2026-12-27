from PIL import Image
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()
im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
# dispatch strip
crop = im.crop((1000, 1130, 1500, 1220))
crop = crop.resize((crop.width * 5, crop.height * 5), Image.LANCZOS)
crop.save('/home/thinh/ctf/bypassctf/scratch/jp_dispatch.png')
for rot in (0, 90, 180, 270):
    c2 = crop.rotate(rot, expand=True)
    c2.save(f'/home/thinh/ctf/bypassctf/scratch/jp_dispatch_r{rot}.png')
    res, _ = ocr(f'/home/thinh/ctf/bypassctf/scratch/jp_dispatch_r{rot}.png')
    print("rot", rot, [(t, round(float(c), 2)) for _, t, c in (res or [])])
