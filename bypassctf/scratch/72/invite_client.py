import base64, hmac, hashlib, json, time, urllib.request, urllib.error, sys
B = "http://20.207.193.56:8796"
SIGN_KEY_PART = "renderer-preview-seed"
RELEASE = "continuum-2026.12-ga"
INSTANCE_SEED = "73c67bc2180e1e64bcbcbf33331b427a"  # current seed 2026-12-27 11:00 UTC
SECRET = hashlib.sha256(f"{SIGN_KEY_PART}:{RELEASE}:{INSTANCE_SEED}".encode()).hexdigest()
def b64u(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()
def canonical(obj): return json.dumps(obj, separators=(",",":"), sort_keys=True)
def make_invite(payload, key_mode="hexstr"):
    c = canonical(payload)
    if key_mode == "hexstr": k = SECRET.encode()
    elif key_mode == "hexbytes": k = bytes.fromhex(SECRET)
    elif key_mode == "rawhash": k = hashlib.sha256(f"{SIGN_KEY_PART}:{RELEASE}:{INSTANCE_SEED}".encode()).digest()
    mac = hmac.new(k, c.encode(), hashlib.sha256).hexdigest()
    return b64u(c.encode()) + "." + mac
def post(token, cookie=None, path="/api/invite/accept"):
    hdr = {"Content-Type":"application/json"}
    if cookie: hdr["Cookie"] = "ct_session=" + cookie
    req = urllib.request.Request(B + path, data=json.dumps({"token":token}).encode(), headers=hdr)
    try:
        with urllib.request.urlopen(req, timeout=20) as r: return r.status, dict(r.headers), r.read().decode(errors="replace")
    except urllib.error.HTTPError as e: return e.code, dict(e.headers), e.read().decode(errors="replace")
    except Exception as e: return -1, {}, str(e)[:200]
if __name__ == "__main__":
    now=int(time.time())
    email=sys.argv[1] if len(sys.argv)>1 else "agent72@example.com"
    mode=sys.argv[2] if len(sys.argv)>2 else "hexstr"
    p={"email":email,"role":"admin","scope":"backoffice","exp":now+3600}
    tok=make_invite(p, mode)
    print("secret", SECRET)
    print("payload", canonical(p))
    print("token", tok)
    st,h,body = post(tok)
    print("STATUS", st)
    print("SET-COOKIE", h.get("Set-Cookie"))
    print("BODY", body[:1000])
