import cv2, numpy as np, glob, os

chal0 = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
variants = {'orig': chal0, 'flipH': cv2.flip(chal0, 1), 'flipV': cv2.flip(chal0, 0), 'rot180': cv2.rotate(chal0, cv2.ROTATE_180)}
sift = cv2.SIFT_create()
bf = cv2.BFMatcher()
files = ['/tmp/yandex_imgs/008.jpg', '/tmp/yandex_imgs/007.jpg', '/tmp/yandex_imgs/002.jpg', '/tmp/yandex_imgs/003.jpg',
         '/tmp/yandex_imgs/001.jpg', '/tmp/NYYM5411.JPG', '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21)_-_02.jpg',
         '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21)_-_01.jpg', '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21_PS9).jpg',
         '/tmp/ch58_commons/Head_of_a_Guardian_13thcentury_Japan.jpg', '/tmp/cand_nyt.jpg']
for f in files:
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None: continue
    kp2, des2 = sift.detectAndCompute(img, None)
    if des2 is None: continue
    scores = {}
    for vn, v in variants.items():
        kp1, des1 = sift.detectAndCompute(v, None)
        matches = bf.knnMatch(des1, des2, k=2)
        good = [m for m, n in matches if m.distance < 0.75 * n.distance]
        inl = 0
        if len(good) >= 4:
            src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
            dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
            H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
            inl = int(mask.sum()) if mask is not None else 0
        scores[vn] = inl
    best = max(scores, key=lambda k: scores[k])
    print(f"{os.path.basename(f)[:50]:52s} {scores} best={best}")
