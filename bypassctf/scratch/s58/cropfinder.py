import cv2, numpy as np

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()
for name in ['cand_cloudfront.jpg', 'cand_cms_museum.jpg', 'cand_nyt.jpg', 'cand_imgur.jpg', 'cand_pin_95d1.jpg']:
    f = '/tmp/' + name
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    kp2, des2 = sift.detectAndCompute(img, None)
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
    inl = int(mask.sum())
    h, w = img.shape
    corners = np.float32([[0, 0], [243, 0], [243, 304], [0, 304]]).reshape(-1, 1, 2)
    proj = cv2.perspectiveTransform(corners, H).reshape(-1, 2)
    print(f"\n{name}: img={w}x{h} inliers={inl}")
    print("  corners:", np.round(proj, 1).tolist())
    # also reverse map: where does candidate center map in challenge
    # estimate scale from corner distances
    d0 = np.linalg.norm(proj[1] - proj[0]); d1 = np.linalg.norm(proj[2] - proj[1])
    print(f"  width->{d0:.0f}px height->{d1:.0f}px")
