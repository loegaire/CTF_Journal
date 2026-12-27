import subprocess, os
import cv2, numpy as np

cands = {
 'chappspix_55477362229': 'https://live.staticflickr.com/65535/55477362229_133f5d5fb8_b.jpg',
 'islespunkfan_8399344988': 'https://live.staticflickr.com/8073/8399344988_1bce9c5780_b.jpg',
 'unforth_4982691749': 'https://live.staticflickr.com/4147/4982691749_d22153f443_b.jpg',
}
os.makedirs('/tmp/flickr2', exist_ok=True)
chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()
for k, u in cands.items():
    fn = f'/tmp/flickr2/{k}.jpg'
    subprocess.run(['curl', '-sS', '-L', '--max-time', '30', '-A', 'Mozilla/5.0', '-o', fn, u])
    img = cv2.imread(fn, cv2.IMREAD_GRAYSCALE)
    if img is None:
        print(k, 'download fail'); continue
    print(k, 'size', img.shape[::-1])
    kp2, des2 = sift.detectAndCompute(img, None)
    if des2 is None: continue
    m = bf.knnMatch(des1, des2, k=2)
    good = [a for a, b in m if a.distance < 0.75 * b.distance]
    inl = 0
    corner = None
    if len(good) >= 4:
        src = np.float32([kp1[a.queryIdx].pt for a in good]).reshape(-1, 1, 2)
        dst = np.float32([kp2[a.trainIdx].pt for a in good]).reshape(-1, 1, 2)
        H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
        inl = int(mask.sum())
        corner = np.round(cv2.perspectiveTransform(np.float32([[0,0],[243,0],[243,304],[0,304]]).reshape(-1,1,2), H).reshape(-1,2),0).tolist()
    print("  good", len(good), "inl", inl, "corners", corner)
    # NCC
    h, w = img.shape
    if max(h, w) > 1000:
        s = 1000.0 / max(h, w); img2 = cv2.resize(img, (int(w*s), int(h*s)))
    else:
        img2 = img
    hh, ww = img2.shape
    best = 0
    for cw in range(80, 400, 20):
        ch = int(cw * 304 / 243)
        if cw > ww or ch > hh: continue
        t = cv2.resize(chal, (cw, ch))
        r = cv2.matchTemplate(img2, t, cv2.TM_CCOEFF_NORMED)
        best = max(best, float(r.max()))
    print("  NCC best", round(best, 3))
