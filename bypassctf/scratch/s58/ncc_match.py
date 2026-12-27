import cv2, numpy as np, glob, os

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
files = sorted(glob.glob('/tmp/cms_imgs/*.jpg')) + ['/tmp/yandex_imgs/003.jpg', '/tmp/cand_cloudfront.jpg',
        '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21)_-_02.jpg']
best = []
for f in files:
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None: continue
    h0, w0 = img.shape
    # scale down big images to max 800
    if max(h0, w0) > 800:
        s = 800.0 / max(h0, w0)
        img = cv2.resize(img, (int(w0 * s), int(h0 * s)))
    h, w = img.shape
    top = 0
    for cw in range(60, 260, 20):
        ch = int(cw * 304 / 243)
        if cw > w or ch > h: continue
        t = cv2.resize(chal, (cw, ch))
        r = cv2.matchTemplate(img, t, cv2.TM_CCOEFF_NORMED)
        mn, mx, _, _ = cv2.minMaxLoc(r)
        if mx > top: top = mx
    best.append((top, os.path.basename(f), w, h))
best.sort(reverse=True)
for top, n, w, h in best[:12]:
    print(f"NCC={top:.3f} {w}x{h} {n}")
