import sys
from PIL import Image
try:
    from rapidocr_onnxruntime import RapidOCR
except Exception:
    from rapidocr import RapidOCR
ocr = RapidOCR()
img = sys.argv[1]
res = ocr(img)
if isinstance(res, tuple):
    res = res[0]
for item in (res or []):
    print(item)
