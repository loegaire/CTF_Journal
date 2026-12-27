import json, os, subprocess, sys
import numpy as np
try:
    import cv2
except Exception as e:
    print('no cv2', e); sys.exit(1)
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
d=json.load(open('yandex_sites.json'))
ch=cv2.imread('/home/thinh/ctf/bypassctf/artifacts/extracted/58/unknown_img.jpeg')
sift=cv2.SIFT_create()
k1,d1=sift.detectAndCompute(cv2.cvtColor(ch,cv2.COLOR_BGR2GRAY),None)
print('challenge kp', len(k1), flush=True)
bf=cv2.BFMatcher()
res=[]
for i,e in enumerate(d):
    oi=(e.get('originalImage') or {}).get('url') or ''
    if not oi: continue
    if oi.startswith('//'): oi='https:'+oi
    fn=f'cands_orig/{i:03d}.img'
    if not os.path.exists(fn) or os.path.getsize(fn)<1000:
        r=subprocess.run(['curl','-sL','--max-time','25','-A',UA,oi,'-o',fn],capture_output=True)
        if not os.path.exists(fn) or os.path.getsize(fn)<1000:
            continue
    im=cv2.imread(fn)
    if im is None:
        continue
    k2,d2=sift.detectAndCompute(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),None)
    if d2 is None or len(k2)<10:
        continue
    m=bf.knnMatch(d1,d2,k=2)
    good=[a for a,b in m if a.distance<0.7*b.distance]
    inl=0
    if len(good)>=8:
        src=np.float32([k1[g.queryIdx].pt for g in good]).reshape(-1,1,2)
        dst=np.float32([k2[g.trainIdx].pt for g in good]).reshape(-1,1,2)
        H,mask=cv2.findHomography(src,dst,cv2.RANSAC,5.0)
        if mask is not None: inl=int(mask.sum())
    res.append((inl,len(good),i,e.get('domain'),(e.get('url') or '')[:90]))
    print(i, 'inl',inl,'good',len(good), e.get('domain'), flush=True)
res.sort(reverse=True)
print('=== TOP ===')
for r in res[:15]: print(r)
