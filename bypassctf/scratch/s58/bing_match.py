import subprocess, os
import cv2, numpy as np

urls = [u.strip() for u in open('/home/thinh/ctf/bypassctf/scratch/s58/bing_urls.txt') if u.strip()]
os.makedirs('/tmp/bingimgs', exist_ok=True)
chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()
hits = []
for i, u in enumerate(urls):
    fn = f"/tmp/bingimgs/{i:03d}.jpg"
    if not os.path.exists(fn):
        subprocess.run(["curl", "-sS", "-L", "--max-time", "20", "-A", "Mozilla/5.0 (X11; Linux x86_64) Chrome/152.0", "-o", fn, u], capture_output=True)
    img = cv2.imread(fn, cv2.IMREAD_GRAYSCALE)
    if img is None: continue
    if min(img.shape) < 30: continue
    kp2, des2 = sift.detectAndCompute(img, None)
    if des2 is None: continue
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    if len(good) < 4: continue
    src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
    if H is None: continue
    inl = int(mask.sum())
    if inl >= 6:
        Hinv = np.linalg.inv(H)
        h, w = img.shape
        cc = np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2)
        proj = cv2.perspectiveTransform(cc, Hinv).reshape(-1, 2)
        inside = bool(np.all((proj[:, 0] > -2) & (proj[:, 0] < 245) & (proj[:, 1] > -2) & (proj[:, 1] < 306)))
        hits.append((inl, inside, w, h, u))
hits.sort(reverse=True)
for inl, inside, w, h, u in hits[:20]:
    print(f"inl={inl:3d} inside={inside} {w}x{h} {u[:120]}")
