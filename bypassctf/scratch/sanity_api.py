import json, subprocess

BASE = "https://16.178.198.97:8443"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
COOKIES = "/home/thinh/ctf/bypassctf/scratch/sanity_cookies.txt"

def call(method, path, body=None, extra_headers=None):
    cmd = ["curl", "-sk", "-A", UA, "-b", COOKIES, "-c", COOKIES,
           "-X", method, BASE + path,
           "-H", "Origin: https://16.178.198.97:8443",
           "-H", "Referer: https://16.178.198.97:8443/sanity/",
           "-H", "X-Requested-With: XMLHttpRequest",
           "-w", "\n%{http_code}"]
    if body is not None:
        cmd += ["-H", "Content-Type: application/json", "--data", json.dumps(body)]
    if extra_headers:
        for k, v in extra_headers:
            cmd += ["-H", f"{k}: {v}"]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    out = r.stdout.rsplit("\n", 1)
    code = int(out[-1].split()[0])
    body_txt = out[0] if len(out) > 1 else ""
    try:
        return code, json.loads(body_txt)
    except Exception:
        return code, body_txt[:500]

class Game:
    def __init__(self):
        c, d = call("POST", "/sanity/api/session")
        print("session:", c, json.dumps(d)[:300])
        self.sid = d.get("sessionId")
        self.state = d

    def session(self, restart=False):
        c, d = call("POST", "/sanity/api/session" + ("?restart=1" if restart else ""))
        self.state = d
        if d.get("sessionId"):
            self.sid = d["sessionId"]
        return c, d

    def evaluate(self, edits, delta=True):
        return call("POST", "/sanity/api/evaluate", {"sessionId": self.sid, "edits": edits, "delta": delta})

    def captcha_refresh(self):
        return call("POST", "/sanity/api/captcha/refresh", {"sessionId": self.sid})

    def country_refresh(self):
        return call("POST", "/sanity/api/country/refresh", {"sessionId": self.sid})

    def sacrifice(self, letters):
        return call("POST", "/sanity/api/sacrifice", {"sessionId": self.sid, "letters": letters})

    def lock(self, chars):
        return call("POST", "/sanity/api/lock", {"sessionId": self.sid, "chars": chars})

    def confirm(self, password):
        return call("POST", "/sanity/api/confirm", {"sessionId": self.sid, "password": password})

    def reflex_hit(self):
        return call("POST", "/sanity/api/reflex/hit", {"sessionId": self.sid})

    def finale(self, action, value=None, practice=False, fid=None):
        b = {"sessionId": self.sid, "id": fid, "practice": practice, "action": action}
        if value is not None:
            b["value"] = value
        return call("POST", "/sanity/api/finale", b)

    def claim(self):
        return call("POST", "/sanity/api/claim", {"sessionId": self.sid})

if __name__ == "__main__":
    g = Game()
    print("again:", json.dumps(call("POST", "/sanity/api/session")[1])[:400])
    print("with restart:", json.dumps(g.session(restart=True)[1])[:400])
