import sys,time,json,urllib.request,urllib.error
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/72')
from probe_client import token
B="http://20.207.193.56:8796"
OP=token("operator")
ADMIN=open('/home/thinh/ctf/bypassctf/scratch/72/admin_token.txt').read().strip()
def raw(method, path, data_bytes, cookie=None, ctype="application/json"):
    hdr={"Content-Type":ctype}
    if cookie: hdr["Cookie"]="ct_session="+cookie
    req=urllib.request.Request(B+path, data=data_bytes, headers=hdr, method=method)
    try:
        with urllib.request.urlopen(req, timeout=12) as r: return r.status, r.read(2000)
    except urllib.error.HTTPError as e: return e.code, e.read(2000)
    except Exception as e: return -1, str(e)[:200].encode()
tests=[
 ("login list", "/api/login", b"[]", None),
 ("login null", "/api/login", b"null", None),
 ("login string", "/api/login", b'"abc"', None),
 ("login types", "/api/login", json.dumps({"email":{"a":1},"password":[1,2]}).encode(), None),
 ("login num", "/api/login", json.dumps({"email":123,"password":456}).encode(), None),
 ("register list", "/api/register", b"[]", None),
 ("register types", "/api/register", json.dumps({"email":["x"],"password":{"a":1}}).encode(), None),
 ("invite list", "/api/invite/accept", b"[]", None),
 ("invite token num", "/api/invite/accept", b'{"token":123}', None),
 ("invite token list", "/api/invite/accept", b'{"token":["a","b"]}', None),
 ("invite token dict", "/api/invite/accept", b'{"token":{"a":1}}', None),
 ("probe list", "/api/probe", b"[]", OP),
 ("probe url num", "/api/probe", b'{"url":123}', OP),
 ("probe url list", "/api/probe", b'{"url":["http://x"]}', OP),
 ("probe url dict", "/api/probe", b'{"url":{"a":1}}', OP),
 ("probe bad scheme", "/api/probe", b'{"url":"ftp://x"}', OP),
 ("probe no host", "/api/probe", b'{"url":"http://"}', OP),
 ("probe huge", "/api/probe", b'{"url":"http://'+b"a"*5000+b':9000/"}', OP),
]
for name,path,data,cookie in tests:
    st,body=raw("POST",path,data,cookie)
    print(f"{name:20} -> {st} len={len(body)} {body[:300]!r}", flush=True)
    time.sleep(0.7)
print("DONE")
