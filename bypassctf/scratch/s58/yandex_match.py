import subprocess, os, sys, hashlib
import cv2, numpy as np

os.makedirs('/tmp/yandex_imgs', exist_ok=True)
urls = [u.strip() for u in open('/home/thinh/ctf/bypassctf/scratch/s58/yandex_urls.txt') if u.strip()]
chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()
results = []
for i, u in enumerate(urls):
    fn = f"/tmp/yandex_imgs/{i:03d}.jpg"
    if not os.path.exists(fn):
        subprocess.run(["curl", "-sS", "-L", "--max-time", "25", "-A", "Mozilla/5.0 (X11; Linux x86_64) Chrome/152.0", "-o", fn, u], capture_output=True)
    try:
        img = cv2.imread(fn, cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue
        h, w = img.shape
        if min(h, w) < 20:
            continue
        kp2, des2 = sift.detectAndCompute(img, None)
        if des2 is None:
            continue
        matches = bf.knnMatch(des1, des2, k=2)
        good = [m for m, n in matches if m.distance < 0.75 * n.distance]
        inl = 0
        if len(good) >= 4:
            src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
            dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
            H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
            inl = int(mask.sum()) if mask is not None else 0
        results.append((inl, len(good), w, h, u))
    except Exception as e:
        pass
results.sort(reverse=True)
for inl, g, w, h, u in results[:25]:
    print(f"inl={inl:3d} good={g:3d} {w}x{h} {u[:110]}")
