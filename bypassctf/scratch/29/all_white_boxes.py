import sys; sys.path.insert(0, '/home/thinh/.local/lib/python3.14/site-packages')
from PIL import Image
import numpy as np
from scipy import ndimage
from rapidocr_onnxruntime import RapidOCR

im = Image.open('/home/thinh/ctf/bypassctf/scratch/jackson_plain.png')
arr = np.array(im.convert('RGB')).astype(int)
WHITE=np.array((251,248,235))
mask = (np.abs(arr-WHITE).sum(axis=2) < 40)
# restrict to plates region
reg = mask[80:700, 1000:1910]
md = ndimage.binary_dilation(reg, iterations=1)
lab,n = ndimage.label(md)
ocr = RapidOCR()
boxes=[]
for i in range(1,n+1):
    ys,xs = np.where(lab==i)
    if len(ys) < 100: continue
    by0,by1,bx0,bx1 = ys.min(),ys.max(),xs.min(),xs.max()
    gx0,gy0,gx1,gy1 = 1000+bx0, 80+by0, 1000+bx1, 80+by1
    if (gx1-gx0) > 60: continue
    crop = im.crop((gx0-3,gy0-3,gx1+4,gy1+4))
    big = crop.resize((crop.width*10, crop.height*10), Image.LANCZOS)
    big.save('tmp_num.png')
    res,_ = ocr('tmp_num.png')
    txt = res[0][1] if (res and len(res)>0) else ''
    boxes.append((gx0,gy0,gx1,gy1,txt,len(ys)))
boxes.sort(key=lambda b:(b[1]//30, b[0]))
for b in boxes:
    print(f"box x={b[0]}..{b[2]} y={b[1]}..{b[3]} center=({(b[0]+b[2])/2:.1f},{(b[1]+b[3])/2:.1f}) px={b[5]} ocr={b[4]!r}")
print("total", len(boxes))
