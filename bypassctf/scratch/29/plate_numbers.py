import sys; sys.path.insert(0, '/home/thinh/.local/lib/python3.14/site-packages')
from PIL import Image
import numpy as np
from rapidocr_onnxruntime import RapidOCR

im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
arr = np.array(im.convert('RGB')).astype(int)
WHITE=np.array((251,248,235))
plates = [[1020,112,25,11],[1308,112,25,11],[1596,112,25,11],[1020,438,25,11],[1308,438,25,11],[1596,438,25,11]]
ocr = RapidOCR()
for k,(x0,y0,w,h) in enumerate(plates):
    print("="*20, "PLATE", chr(65+k))
    for r in range(h):
        for c in range(w):
            cx,cy = x0+c*10, y0+r*10
            blk = arr[cy:cy+10, cx:cx+10]
            nw = int((np.abs(blk-WHITE).sum(axis=2) < 30).sum())
            if nw >= 8:
                crop = im.crop((cx-2,cy-2,cx+12,cy+12)).resize((140,140), Image.LANCZOS)
                p='tmp_num.png'; crop.save(p)
                res,_ = ocr(p)
                txt = res[0][1] if res else '?'
                conf = res[0][2] if res else 0
                print(f" r={r:2d} c={c:2d} white={nw} ocr={txt!r} conf={conf:.2f}")
