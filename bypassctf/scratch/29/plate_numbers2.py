import sys; sys.path.insert(0, '/home/thinh/.local/lib/python3.14/site-packages')
from PIL import Image
import numpy as np
from scipy import ndimage
from rapidocr_onnxruntime import RapidOCR

im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
arr = np.array(im.convert('RGB')).astype(int)
WHITE=np.array((251,248,235))
plates = [[1020,112,25,11],[1308,112,25,11],[1596,112,25,11],[1020,438,25,11],[1308,438,25,11],[1596,438,25,11]]
ocr = RapidOCR()
for k,(x0,y0,w,h) in enumerate(plates):
    print("="*20, "PLATE", chr(65+k))
    reg = arr[y0-5:y0+h*10+5, x0-5:x0+w*10+5]
    mask = (np.abs(reg-WHITE).sum(axis=2) < 40)
    # dilate slightly to merge digits within a label
    md = ndimage.binary_dilation(mask, iterations=1)
    lab,n = ndimage.label(md)
    for i in range(1,n+1):
        ys,xs = np.where(lab==i)
        if len(ys) < 20: continue
        by0,by1,bx0,bx1 = ys.min(),ys.max(),xs.min(),xs.max()
        crop = im.crop((x0-5+bx0-3, y0-5+by0-3, x0-5+bx1+4, y0-5+by1+4))
        cw,ch = crop.size
        big = crop.resize((cw*10, ch*10), Image.LANCZOS)
        big.save('tmp_num.png')
        res,_ = ocr('tmp_num.png')
        txt = res[0][1] if res else ''
        # plate cell coords: label center
        cx = (x0-5+(bx0+bx1)/2 - x0)/10
        cy = (y0-5+(by0+by1)/2 - y0)/10
        print(f"  bbox global=({x0-5+bx0},{y0-5+by0})-({x0-5+bx1},{y0-5+by1}) cell≈({cx:.1f},{cy:.1f}) px={len(ys)} ocr={txt!r}")
