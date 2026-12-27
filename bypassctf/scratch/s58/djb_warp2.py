import cv2, numpy as np

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
img = cv2.imread('/tmp/flickr2/djb_38024826202.jpg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
kp2, des2 = sift.detectAndCompute(img, None)
bf = cv2.BFMatcher()
m = bf.knnMatch(des1, des2, k=2)
good = [a for a, b in m if a.distance < 0.75 * b.distance]
src = np.float32([kp1[a.queryIdx].pt for a in good]).reshape(-1, 1, 2)
dst = np.float32([kp2[a.trainIdx].pt for a in good]).reshape(-1, 1, 2)
H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
print("inliers", int(mask.sum()))
for label, M in [("H", H), ("Hinv", np.linalg.inv(H))]:
    warp = cv2.warpPerspective(img, M, (243, 304))
    mm = cv2.warpPerspective(np.full(img.shape, 255, np.uint8), M, (243, 304)) > 0
    if mm.sum() > 100:
        a = chal[mm].astype(float); b = warp[mm].astype(float)
        print(label, "overlap", round(float(mm.mean()), 2), "corr", round(float(np.corrcoef(a, b)[0, 1]), 3))
    else:
        print(label, "empty")
# also warp challenge to candidate frame
w2 = cv2.warpPerspective(chal, H, (img.shape[1], img.shape[0]))
print("warp chal->cand nonzero", float((w2 > 0).mean()))
