import cv2, numpy as np, glob, os
chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()
files = glob.glob('/tmp/ch58_commons/*.jpg')
for f in files:
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print("bad", f); continue
    # downscale if huge
    h, w = img.shape
    scale = 1.0
    if max(h, w) > 3000:
        scale = 3000.0 / max(h, w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)))
    kp2, des2 = sift.detectAndCompute(img, None)
    if des2 is None: continue
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    inl = 0
    if len(good) >= 4:
        src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
        dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
        H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
        inl = int(mask.sum()) if mask is not None else 0
    print(f"{os.path.basename(f):60s} dims={img.shape[::-1]} good={len(good):3d} inliers={inl}")
