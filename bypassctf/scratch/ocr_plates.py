import sys
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
for k in range(6):
    p = f'/home/thinh/ctf/bypassctf/scratch/jp_plate{k}.png'
    res, _ = ocr(p)
    print("plate", k, "->", [(t, round(float(c), 2)) for _, t, c in (res or [])])
