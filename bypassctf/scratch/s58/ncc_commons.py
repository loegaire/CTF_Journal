import cv2, numpy as np, glob, os

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
files = glob.glob('/tmp/ch58_commons/*.jpg') + ['/tmp/ps9_museum.jpg']
for f in files:
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None: continue
    h0, w0 = img.shape
    if max(h0, w0) > 1200:
        s = 1200.0 / max(h0, w0)
        img = cv2.resize(img, (int(w0 * s), int(h0 * s)))
    h, w = img.shape
    top = 0
    arg = None
    for cw in range(80, 400, 20):
        ch = int(cw * 304 / 243)
        if cw > w or ch > h: continue
        t = cv2.resize(chal, (cw, ch))
        r = cv2.matchTemplate(img, t, cv2.TM_CCOEFF_NORMED)
        mn, mx, ml, mloc = cv2.minMaxLoc(r)
        if mx > top: top, arg = mx, (cw, ch, mloc)
    print(f"{os.path.basename(f)[:55]:57s} NCC={top:.3f} {arg}")
