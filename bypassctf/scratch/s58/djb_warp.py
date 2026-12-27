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
# H maps challenge->candidate
H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
print("inliers", int(mask.sum()), "of", len(good))
# warp candidate into challenge frame: need inverse homography
Hinv = np.linalg.inv(H)
warp = cv2.warpPerspective(img, Hinv, (243, 304))
mm = cv2.warpPerspective(np.full(img.shape, 255, np.uint8), Hinv, (243, 304)) > 0
print("overlap", float(mm.mean()))
a = chal[mm].astype(float); b = warp[mm].astype(float)
print("pixel corr:", float(np.corrcoef(a, b)[0, 1]))
# Save side-by-side
import PIL.Image as I
side = np.hstack([chal, warp])
I.fromarray(side).resize((243 * 2 * 2, 304 * 2)).save('/tmp/djb_side.png')
print("saved side")
