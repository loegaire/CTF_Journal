import json, subprocess, sys, time

BASE = "https://16.178.198.97:8443"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
CTF_COOKIE = open('/home/thinh/ctf/bypassctf/dumps/cookie_header_auth.txt').read().strip()
JAR = "/home/thinh/ctf/bypassctf/scratch/sanity_jar.txt"

def sh(cmd, timeout=90):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)

def new_app_session():
    r = sh(["curl", "-s", "-A", UA, "-H", f"Cookie: {CTF_COOKIE}",
            "https://bypassctf.isdf.tech/play/sanity"])
    m = re.search(r'name="ticket" value="([a-f0-9]+)"', r.stdout) if (re := __import__("re")) else None
    if not m:
        print("no ticket:", r.stdout[:200]); sys.exit(1)
    rr = sh(["curl", "-sk", "-A", UA, "-c", JAR, "-X", "POST",
             "https://16.178.198.97:8443/enter",
             "-H", "Referer: https://bypassctf.isdf.tech/play/sanity",
             "-H", "Origin: https://bypassctf.isdf.tech",
             "--data-urlencode", f"ticket={m.group(1)}",
             "-o", "/dev/null", "-w", "%{http_code}"])
    print("enter:", rr.stdout)

import re

def api(path, body=None):
    cmd = ["curl", "-sk", "-A", UA, "-b", JAR, "-c", JAR, "-X", "POST", BASE + path,
           "-H", "Origin: https://16.178.198.97:8443",
           "-H", "Referer: https://16.178.198.97:8443/sanity/",
           "-w", "\n%{http_code}"]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "--data", json.dumps(body)]
    r = sh(cmd)
    out = r.stdout.rsplit("\n", 1)
    code = int(out[-1].split()[0])
    try:
        return code, json.loads(out[0])
    except Exception:
        return code, out[0][:400]

def type_text(sid, text, batch=8, verbose=True):
    segs = [text[i:i+batch] for i in range(0, len(text), batch)] or [""]
    for i, seg in enumerate(segs):
        c, d = api("/sanity/api/evaluate", {"sessionId": sid, "edits": [{"char": ch} for ch in seg], "delta": True})
        if verbose:
            print(f"  batch {i} ({seg!r}): {c} {json.dumps(d)[:600]}")
        if c != 200:
            return c, d
    return 200, d

if __name__ == "__main__":
    new_app_session()
    c, d = api("/sanity/api/session")
    print("session:", c, json.dumps(d)[:250])
    sid = d["sessionId"]
    c, d = type_text(sid, "0123456789abcdefghij")
    print("after typing:", c, json.dumps(d)[:2500])
