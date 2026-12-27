import cv2, numpy as np
chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
f = '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21)_-_02.jpg'
img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
h0, w0 = img.shape
img2 = cv2.resize(img, (1575, 3000))
sx, sy = 1575 / w0, 3000 / h0
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
kp2, des2 = sift.detectAndCompute(img2, None)
bf = cv2.BFMatcher()
matches = bf.knnMatch(des1, des2, k=2)
good = [m for m, n in matches if m.distance < 0.75 * n.distance]
src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
print("inliers:", int(mask.sum()), "of", len(good))
corners = np.float32([[0, 0], [243, 0], [243, 304], [0, 304]]).reshape(-1, 1, 2)
proj = cv2.perspectiveTransform(corners, H).reshape(-1, 2)
print("corners in resized (1575x3000):", np.round(proj, 1).tolist())
print("corners in original (2240x4264):", np.round(proj / [sx, sy], 1).tolist())
print("image size original:", w0, h0)
