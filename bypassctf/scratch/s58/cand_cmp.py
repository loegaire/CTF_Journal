import subprocess, sys
from PIL import Image
import numpy as np

cands = {
 "nyt": "https://static01.nyt.com/images/2016/02/26/arts/26KAMAKURA/26KAMAKURA-facebookJumbo-v3.jpg",
 "fpl": "https://fashionpluslifestyle.wordpress.com/wp-content/uploads/2016/01/01_0.jpg",
 "tripadvisor": "https://media-cdn.tripadvisor.com/media/photo-s/0d/da/c8/c8/kamakura-exhibition-in.jpg",
 "pin_a48f": "https://i.pinimg.com/originals/a4/8f/4e/a48f4e6afc6f84f78f9b3492b0d37896.jpg",
 "pin_95d1": "https://i.pinimg.com/originals/95/d1/35/95d1358d04d0c68549f45d1f0ee28529.jpg",
 "imgur": "https://i.imgur.com/SKqxdx0.jpeg",
 "pin_371e": "https://i.pinimg.com/originals/37/1e/94/371e94226b9abef816d0ce381e91ead3.jpg",
 "pin_96cd": "https://i.pinimg.com/736x/96/cd/f2/96cdf22528333d800f1fc1f9a25515f2.jpg",
 "cms_museum": "https://cms-images.brooklynmuseum.org/76f79d5f0dfec2690d6cb10ff564d1452d13238a-1024x1024.jpg",
 "cloudfront": "https://d38j47429xlmat.cloudfront.net/mobile-uploads/7CA00732-0E08-4E1B-B55B-4471FB5A8A8A.png",
}
chal = Image.open('/home/thinh/ctf/bypassctf/scratch/s58/unknown_img.jpeg')
def prep(im, size=(48, 48)):
    g = im.convert("L").resize(size)
    a = np.array(g, dtype=float)
    a -= a.mean()
    return a / (np.linalg.norm(a) + 1e-9)
c = prep(chal)
for k, u in cands.items():
    fn = f"/tmp/cand_{k}.jpg"
    r = subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0 (X11; Linux x86_64) Chrome/152.0", "-o", fn, u], capture_output=True, timeout=60)
    try:
        im = Image.open(fn)
        h, w = im.size
        # aspect crop to challenge aspect 243/304
        target = 243 / 304
        if w / h > target:
            nw = int(h * target); x0 = (w - nw) // 2; cc = im.crop((x0, 0, x0 + nw, h))
        else:
            nh = int(w / target); y0 = (h - nh) // 2; cc = im.crop((0, y0, w, y0 + nh))
        corr = float((c * prep(cc)).sum())
        corr_full = float((c * prep(im)).sum())
        print(f"{k:12s} {im.size} corr={corr:.3f} corr_full={corr_full:.3f}")
    except Exception as e:
        print(k, "err", str(e)[:60])
