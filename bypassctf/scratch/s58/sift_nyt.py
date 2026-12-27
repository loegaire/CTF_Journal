import cv2, numpy as np, glob, os

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()
for f in sorted(glob.glob('/tmp/nyt_*.jpg')):
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None: continue
    h, w = img.shape
    kp2, des2 = sift.detectAndCompute(img, None)
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    inl = 0
    corners = None
    if len(good) >= 4:
        src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
        dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
        H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
        inl = int(mask.sum())
        corners = np.round(cv2.perspectiveTransform(np.float32([[0,0],[243,0],[243,304],[0,304]]).reshape(-1,1,2), H).reshape(-1,2), 0).tolist()
    print(f"{os.path.basename(f):22s} {w}x{h} good={len(good):3d} inl={inl} corners={corners}")
