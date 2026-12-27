import json, re, subprocess

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
CTF_COOKIE = open('/home/thinh/ctf/bypassctf/dumps/cookie_header_auth.txt').read().strip()

def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=90)

# 1. fresh ticket
r = sh(["curl", "-s", "-A", UA, "-H", f"Cookie: {CTF_COOKIE}",
        "https://bypassctf.isdf.tech/play/sanity"])
m = re.search(r'name="ticket" value="([a-f0-9]+)"', r.stdout)
ticket = m.group(1)
print("ticket", ticket[:16], "...")

# 2. enter with ticket (fresh cookie jar)
r = sh(["curl", "-sk", "-A", UA, "-c", "/tmp/sj.txt", "-X", "POST",
        "https://16.178.198.97:8443/enter", "--data-urlencode", f"ticket={ticket}",
        "-D", "/tmp/eh.txt", "-o", "/dev/null", "-w", "%{http_code}"])
print("enter:", r.stdout)
print([l for l in open('/tmp/eh.txt') if 'set-cookie' in l.lower()])

# 3. session
def api(path, body=None, jar="/tmp/sj.txt"):
    cmd = ["curl", "-sk", "-A", UA, "-b", jar, "-c", jar,
           "-X", "POST", "https://16.178.198.97:8443" + path,
           "-H", "Origin: https://16.178.198.97:8443",
           "-H", "Referer: https://16.178.198.97:8443/sanity/",
           "-w", "\n%{http_code}"]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "--data", json.dumps(body)]
    rr = sh(cmd)
    out = rr.stdout.rsplit("\n", 1)
    code = int(out[-1].split()[0])
    try:
        return code, json.loads(out[0])
    except Exception:
        return code, out[0][:300]

c, d = api("/sanity/api/session")
print("session:", c, json.dumps(d)[:300])
sid = d.get("sessionId")

def chars(t): return [{"char": ch} for ch in t]

c, d = api("/sanity/api/evaluate", {"sessionId": sid, "edits": chars("abcd1234"), "delta": True})
print("eval:", c, json.dumps(d)[:500])
