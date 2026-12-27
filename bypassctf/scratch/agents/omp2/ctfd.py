import json, re, subprocess, sys, os
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
BASE = "https://bypassctf.isdf.tech"
ROOT = "/home/thinh/ctf/bypassctf"

def cookie():
    return open(os.path.join(ROOT, "dumps/cookie_header_auth.txt")).read().strip()

def curl(args, timeout=30):
    r = subprocess.run(["curl", "-sS", "--max-time", str(timeout), "-H", f"User-Agent: {UA}", "-H", f"Cookie: {cookie()}"] + args, capture_output=True, text=True)
    return r.stdout

def nonce():
    html = curl([f"{BASE}/challenges"])
    m = re.search(r"csrfNonce'?: ?\"([a-f0-9]+)\"", html)
    return m.group(1) if m else None

def api(path, method="GET", data=None):
    n = nonce()
    args = ["-X", method, f"{BASE}{path}", "-H", f"CSRF-Token: {n}", "-H", "Content-Type: application/json"]
    if data is not None: args += ["-d", json.dumps(data)]
    out = curl(args)
    try: return json.loads(out)
    except Exception: return {"raw": out[:300]}

def get_hint(cid, hid):
    return api(f"/api/v1/unlock", "POST", {"challenge_id": cid, "hint_id": hid})

def submit(cid, flag):
    return api("/api/v1/challenges/attempt", "POST", {"challenge_id": cid, "submission": flag})
