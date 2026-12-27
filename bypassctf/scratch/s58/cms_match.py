import subprocess, re, os
import cv2, numpy as np

hashes = ["25b81285f025cf248ea29b8f28a8f4cd869deb62", "ff4037ee52aa13756060cb4098a0a04aa6a38178",
          "7b1210d6a480b9fd4efc65367890197bcd7229f0", "cc509ddfb886f433fea037953e3ebc84360163d6",
          "a98dfdf27b960571ee6c63351e935648525cb4a5", "1b7204f423150310a03e0845618a9bdb7b127898",
          "cb06e7b81cfaa1c074b72036b3323715e48df94f", "287c521b843dd11ba9de0dc7430ab0a6f1854fa7",
          "534a8c3cc93cf26a04124d2c2c5b7bd40c728139", "b3b8e109500bc2ba30b705a504d8fe7762e30574",
          "37dc62f3b02dd42702e0ad363226e9f877763d41", "76f79d5f0dfec2690d6cb10ff564d1452d13238a",
          "2fb3e149f12637e09ec14d6451787b746bec6d79", "999734d4c07618766667f0d6fe568ac2b53c3fed",
          "4e5b42103c219d59509516b26ad6d674253a412a"]
os.makedirs('/tmp/cms_imgs', exist_ok=True)
chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()
for h in hashes:
    fn = f"/tmp/cms_imgs/{h[:8]}.jpg"
    if not os.path.exists(fn):
        url = f"https://cms-images.brooklynmuseum.org/{h}-1024x1024.jpg"
        subprocess.run(["curl", "-sS", "-L", "--max-time", "30", "-A", "Mozilla/5.0", "-o", fn, url])
    img = cv2.imread(fn, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(h[:8], "fail"); continue
    kp2, des2 = sift.detectAndCompute(img, None)
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    inl = 0
    if len(good) >= 4:
        src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
        dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
        H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
        inl = int(mask.sum()) if mask is not None else 0
    print(f"{h[:8]} {img.shape[1]}x{img.shape[0]} good={len(good):3d} inl={inl}")
