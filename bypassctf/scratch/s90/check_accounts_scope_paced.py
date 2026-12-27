import glob, json, urllib.request, urllib.error, urllib.parse, http.cookiejar, re, time
B="http://20.207.193.56:8800"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
for fn in sorted(glob.glob('*_creds.txt')):
    try:
        parts=open(fn).read().split()
        if len(parts)<2: continue
        email,pw=parts[0],parts[1]
    except Exception as e:
        continue
    cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    try:
        op.open(urllib.request.Request(B+"/signin", data=urllib.parse.urlencode({"email":email,"password":pw}).encode(), headers={"User-Agent":UA,"Content-Type":"application/x-www-form-urlencoded"}), timeout=20).read()
    except Exception as e:
        print(fn, email, "signin ERR", str(e)[:50]); continue
    lsid={c.name:c.value for c in cj}.get('lsid','')
    def post_bulk():
        r=urllib.request.Request(B+"/api/seller/bulk", data=b'{"manifest":"{}","sig":"x"}', headers={"User-Agent":UA,"Content-Type":"application/json","Cookie":"lsid="+lsid}, method="POST")
        try:
            with urllib.request.urlopen(r, timeout=20) as resp: return resp.read().decode()
        except urllib.error.HTTPError as e: return e.read().decode()
    time.sleep(0.4)
    b=post_bulk()
    time.sleep(0.4)
    page=op.open(urllib.request.Request(B+"/seller", headers={"User-Agent":UA}), timeout=20).read().decode()
    has_dash=('bulk-btn' in page) or ('manifest' in page)
    print(fn, email, "| bulk:", b[:90], "| dashboard:", has_dash, flush=True)
