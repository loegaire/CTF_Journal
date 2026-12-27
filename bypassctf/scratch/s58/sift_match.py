import cv2, glob, sys

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
print("chal kps:", len(kp1))
bf = cv2.BFMatcher()
files = sorted(glob.glob('/tmp/cand_*.jpg')) + ['/home/thinh/ctf/bypassctf/scratch/s58/commons_guardian.jpg']
for f in files:
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None:
        continue
    kp2, des2 = sift.detectAndCompute(img, None)
    if des2 is None or len(kp2) < 5:
        print(f, "no kps"); continue
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    inliers = 0
    if len(good) >= 4:
        src = [kp1[m.queryIdx].pt for m in good]
        dst = [kp2[m.trainIdx].pt for m in good]
        import numpy as np
        H, mask = cv2.findHomography(np.float32(src), np.float32(dst), cv2.RANSAC, 5.0)
        inliers = int(mask.sum()) if mask is not None else 0
    print(f"{f.split('/')[-1]:22s} kps={len(kp2):5d} good={len(good):4d} inliers={inliers}")
