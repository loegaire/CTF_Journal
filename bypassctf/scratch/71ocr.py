from PIL import Image, ImageOps
from rapidocr_onnxruntime import RapidOCR
import numpy as np
im=Image.open('artifacts/openfiles/71_wowww.png').convert('RGB')
W,H=im.size
engine=RapidOCR()
def try_ocr(img, tag):
    res,_=engine(np.array(img))
    if res:
        for it in res:
            print(tag, repr(it[1]), round(float(it[2]),2))
    else:
        print(tag, 'no text')
try_ocr(im, 'orig')
big=im.resize((W*2,H*2), Image.LANCZOS)
try_ocr(big, 'x2')
# crops
for iy in range(3):
    for ix in range(3):
        c=im.crop((ix*W//3, iy*H//3, (ix+1)*W//3, (iy+1)*H//3)).resize((W//3*2, H//3*2), Image.LANCZOS)
        try_ocr(c, f'crop{iy}{ix}')
