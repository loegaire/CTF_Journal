import cv2, numpy as np, glob, os

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()

cands = {
 'nyt_sq320': '/tmp/yandex_imgs/008.jpg',
 'nyt_artLarge': '/tmp/yandex_imgs/007.jpg',
 'pin_236': '/tmp/yandex_imgs/009.jpg',
 'cms_1b72': '/tmp/yandex_imgs/002.jpg',
 'cloudfront': '/tmp/yandex_imgs/003.jpg',
 'cms_76f7': '/tmp/yandex_imgs/001.jpg',
 'nyt_jumbo': '/tmp/yandex_imgs/004.jpg',
 'tp': '/tmp/NYYM5411.JPG',
 'mabel02': '/tmp/ch58_commons/Head_of_a_Guardian_(Brooklyn_Museum_86.21)_-_02.jpg',
 'alamy': '/tmp/yandex_imgs/010.jpg',
}
for name, f in cands.items():
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(name, "missing"); continue
    kp2, des2 = sift.detectAndCompute(img, None)
    matches = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in matches if m.distance < 0.75 * n.distance]
    src = np.float32([kp1[m.queryIdx].pt for m in good]).reshape(-1, 1, 2)
    dst = np.float32([kp2[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
    H, mask = cv2.findHomography(dst, src, cv2.RANSAC, 5.0)  # candidate -> challenge coords
    if H is None:
        print(name, "no H"); continue
    warp = cv2.warpPerspective(img, H, (243, 304))
    m = cv2.warpPerspective(np.full(img.shape, 255, np.uint8), H, (243, 304)) > 0
    a = chal[m].astype(float); b = warp[m].astype(float)
    if len(a) < 100:
        print(name, "tiny overlap", len(a)); continue
    corr = np.corrcoef(a, b)[0, 1]
    print(f"{name:14s} overlap={m.mean():.2f} pixel_corr={corr:.3f}")
