import cv2, numpy as np, glob, os

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()
res = []
for f in sorted(glob.glob('/tmp/yandex_imgs/*.jpg')):
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None: continue
    if min(img.shape) < 30: continue
    kp2, des2 = sift.detectAndCompute(img, None)
    if des2 is None: continue
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    if len(good) < 6: continue
    src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(dst, src, cv2.RANSAC, 5.0)
    if H is None: continue
    inl = int(mask.sum())
    warp = cv2.warpPerspective(img, H, (243, 304))
    mm = cv2.warpPerspective(np.full(img.shape, 255, np.uint8), H, (243, 304)) > 0
    if mm.sum() < 500: continue
    a = chal[mm].astype(float); b = warp[mm].astype(float)
    corr = float(np.corrcoef(a, b)[0, 1])
    res.append((corr, inl, float(mm.mean()), os.path.basename(f)))
res.sort(reverse=True)
for corr, inl, ov, n in res[:15]:
    print(f"corr={corr:.3f} inl={inl:3d} overlap={ov:.2f} {n}")
