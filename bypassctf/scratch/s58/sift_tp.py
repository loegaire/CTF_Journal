import cv2, numpy as np

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
cand = cv2.imread('/tmp/NYYM5411.JPG', cv2.IMREAD_GRAYSCALE)
print("sizes", chal.shape, cand.shape)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
kp2, des2 = sift.detectAndCompute(cand, None)
bf = cv2.BFMatcher()
matches = bf.knnMatch(des1, des2, k=2)
good = [m for m, n in matches if m.distance < 0.75 * n.distance]
print("good", len(good))
if len(good) >= 4:
    src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
    print("inliers:", int(mask.sum()))
    corners = np.float32([[0, 0], [243, 0], [243, 304], [0, 304]]).reshape(-1, 1, 2)
    print("corners mapped:", np.round(cv2.perspectiveTransform(corners, H).reshape(-1, 2), 1).tolist())
    print("cand size w,h:", cand.shape[1], cand.shape[0])
