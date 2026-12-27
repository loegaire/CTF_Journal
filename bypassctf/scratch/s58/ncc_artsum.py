import cv2, numpy as np

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
img = cv2.imread('/tmp/artsum/04.jpg', cv2.IMREAD_GRAYSCALE)
print("cand", img.shape)
h, w = img.shape
for cw in range(120, 420, 20):
    ch = int(cw * 304 / 243)
    if cw > w or ch > h: continue
    t = cv2.resize(chal, (cw, ch))
    r = cv2.matchTemplate(img, t, cv2.TM_CCOEFF_NORMED)
    print(cw, ch, round(float(r.max()), 3))
