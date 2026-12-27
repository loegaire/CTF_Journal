import json, urllib.request, urllib.error, concurrent.futures as cf
B="http://20.207.193.56:8800"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
lsid=[l.split('\t')[-1].strip() for l in open('/tmp/lum3.txt') if 'lsid' in l][0]
H={'Content-Type':'application/json','User-Agent':UA,'Cookie':'lsid='+lsid}
def post(i):
    payload={"store":f"SpiceRoute{i}","profile":{"description":"Authentic spices"}}
    r=urllib.request.Request(B+'/api/seller/apply', data=json.dumps(payload).encode(), headers=H)
    try:
        with urllib.request.urlopen(r,timeout=25) as resp: return i, resp.status, resp.read().decode()
    except urllib.error.HTTPError as e: return i, e.code, e.read().decode()
    except Exception as e: return i, -1, str(e)
with cf.ThreadPoolExecutor(max_workers=20) as ex:
    res=list(ex.map(post, range(20)))
for i,st,b in res: print(i, st, b[:120])
import collections
print(collections.Counter(b for _,_,b in res))
