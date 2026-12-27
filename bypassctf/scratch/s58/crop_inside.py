import cv2, numpy as np, glob, os

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()

files = []
files += glob.glob('/tmp/yandex_imgs/*.jpg')
files += ['/tmp/NYYM5411.JPG', '/tmp/cand_nyt.jpg', '/tmp/cand_cms_museum.jpg',
          '/tmp/cand_cloudfront.jpg', '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21)_-_02.jpg']
out = []
for f in files:
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None: continue
    h, w = img.shape
    if min(h, w) < 20: continue
    kp2, des2 = sift.detectAndCompute(img, None)
    if des2 is None: continue
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    if len(good) < 6: continue
    src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
    if H is None: continue
    inl = int(mask.sum())
    Hinv = np.linalg.inv(H)
    cc = np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2)
    proj = cv2.perspectiveTransform(cc, Hinv).reshape(-1, 2)
    inside = np.all((proj[:, 0] > -2) & (proj[:, 0] < 245) & (proj[:, 1] > -2) & (proj[:, 1] < 306))
    # area fraction of challenge covered by candidate
    poly = proj.astype(np.float32)
    area = cv2.contourArea(poly) / (243.0 * 304.0)
    out.append((inl, inside, float(area), w, h, f))
out.sort(reverse=True)
for inl, inside, area, w, h, f in out[:20]:
    print(f"inl={inl:3d} cand_inside_chal={inside!s:5s} cover={area:.2f} {w}x{h} {os.path.basename(f)}")
