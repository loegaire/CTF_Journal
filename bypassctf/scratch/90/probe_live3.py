import urllib.request, urllib.error, time
B="http://20.207.193.56:8800"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
lsid=open('fuzz/lsid.txt').read().strip()
def req(path, timeout=20):
    r=urllib.request.Request(B+path, headers={"User-Agent":UA,"Cookie":"lsid="+lsid})
    time.sleep(0.4)
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp: return resp.status, resp.read().decode('utf8','replace')
    except urllib.error.HTTPError as e: return e.code, e.read().decode('utf8','replace')
    except Exception as e: return -1, str(e)
paths=[]
for pre in ['/store','/stores','/api/store','/api/stores','/api/seller/store','/seller/store','/shop/store','/api/public/store','/api/market','/api/sellers']:
    for suf in ['','/1','/2','/new','/pending','/applications','/list']:
        paths.append(pre+suf)
seen=set()
for p in paths:
    if p in seen: continue
    seen.add(p)
    st,b=req(p)
    if st!=404:
        print(p, st, len(b), b[:100].replace('\n',' '))
print("done", len(seen))
