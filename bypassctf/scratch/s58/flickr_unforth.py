import cv2, numpy as np

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
img = cv2.imread('/tmp/flickr2/unforth_4982691749.jpg', cv2.IMREAD_GRAYSCALE)
print("cand size", None if img is None else img.shape[::-1])
if img is not None:
    sift = cv2.SIFT_create()
    kp1, des1 = sift.detectAndCompute(chal, None)
    kp2, des2 = sift.detectAndCompute(img, None)
    bf = cv2.BFMatcher()
    m = bf.knnMatch(des1, des2, k=2)
    good = [a for a, b in m if a.distance < 0.75 * b.distance]
    print("good", len(good))
    if len(good) >= 4:
        src = np.float32([kp1[a.queryIdx].pt for a in good]).reshape(-1, 1, 2)
        dst = np.float32([kp2[a.trainIdx].pt for a in good]).reshape(-1, 1, 2)
        H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
        print("inl", int(mask.sum()))
        print("corners", np.round(cv2.perspectiveTransform(np.float32([[0,0],[243,0],[243,304],[0,304]]).reshape(-1,1,2), H).reshape(-1,2),0).tolist())
    h, w = img.shape
    best = 0
    for cw in range(80, 400, 20):
        chh = int(cw * 304 / 243)
        if cw > w or chh > h: continue
        t = cv2.resize(chal, (cw, chh))
        r = cv2.matchTemplate(img, t, cv2.TM_CCOEFF_NORMED)
        best = max(best, float(r.max()))
    print("NCC best", round(best, 3))
