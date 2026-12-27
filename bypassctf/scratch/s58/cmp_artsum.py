import cv2, numpy as np, glob, os

chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
for f in sorted(glob.glob('/tmp/artsum/*.jpg')):
    img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if img is None: continue
    r = cv2.resize(img, (243, 304))
    corr = float(np.corrcoef(chal.astype(float).ravel(), r.astype(float).ravel())[0, 1])
    print(f"{os.path.basename(f)} {img.shape[1]}x{img.shape[0]} direct_corr={corr:.3f}")
