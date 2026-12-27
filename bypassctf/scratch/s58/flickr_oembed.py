import subprocess, json, os
import cv2, numpy as np

ids = ['4486439333', '4602804480', '4602805654', '4602808836', '55477362229', '8399344988',
       '4602001717', '14473584357', '4602815736', '4618127852', '6918350666', '4602200137',
       '4982691749', '4602193149', '4602806776', '4618135288', '51835923917', '8164549322',
       '52419387565', '4602804480']
ids = list(dict.fromkeys(ids))
os.makedirs('/tmp/flickr', exist_ok=True)
chal = cv2.imread('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg', cv2.IMREAD_GRAYSCALE)
sift = cv2.SIFT_create()
kp1, des1 = sift.detectAndCompute(chal, None)
bf = cv2.BFMatcher()
for pid in ids:
    url = f"https://www.flickr.com/services/oembed/?url=https://www.flickr.com/photo.gne?id={pid}&format=json"
    r = subprocess.run(['curl', '-sS', '--max-time', '25', '-A', 'Mozilla/5.0', url], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
    except Exception:
        print(pid, "no json", r.stdout[:80]); continue
    print(pid, "|", j.get('title'), "| by", j.get('author_name'), "|", j.get('author_url'))
    tn = j.get('thumbnail_url') or ''
    if not tn: continue
    fn = f'/tmp/flickr/{pid}.jpg'
    subprocess.run(['curl', '-sS', '-L', '--max-time', '25', '-A', 'Mozilla/5.0', '-o', fn, tn])
    img = cv2.imread(fn, cv2.IMREAD_GRAYSCALE)
    if img is None: continue
    kp2, des2 = sift.detectAndCompute(img, None)
    if des2 is None: continue
    m = bf.knnMatch(des1, des2, k=2)
    good = [a for a, b in m if a.distance < 0.75 * b.distance]
    inl = 0
    if len(good) >= 4:
        src = np.float32([kp1[a.queryIdx].pt for a in good]).reshape(-1, 1, 2)
        dst = np.float32([kp2[a.trainIdx].pt for a in good]).reshape(-1, 1, 2)
        H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
        inl = int(mask.sum()) if mask is not None else 0
    print("   thumb", img.shape[::-1], "good", len(good), "inl", inl)
