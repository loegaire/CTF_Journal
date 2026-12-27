import json, base64, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api import post, call

OUT = os.path.dirname(os.path.abspath(__file__)) + "/imgs"
os.makedirs(OUT, exist_ok=True)

def chars(t):
    return [{"char": c} for c in t]

def sess(restart=False):
    return post("/sanity/api/session" + ("?restart=1" if restart else ""))

def ev(sid, text, delta=True):
    return post("/sanity/api/evaluate", {"sessionId": sid, "edits": [chars(text)], "delta": delta})

def save_img(rid, kind, b64):
    hdr, data = b64.split(",", 1)
    ext = "png" if "png" in hdr else "jpg"
    fn = f"{OUT}/{kind}{rid:02d}.{ext}"
    open(fn, "wb").write(base64.b64decode(data))
    return fn

def summarize(resp):
    if not isinstance(resp, dict):
        return resp
    out = {k: v for k, v in resp.items() if k != "rules"}
    rules = resp.get("rules") or []
    out["rules"] = []
    for r in rules:
        e = r.get("extra") or {}
        info = {k: v for k, v in r.items() if k not in ("promptImage", "noteImage", "extra")}
        if "promptImage" in r:
            info["promptFile"] = save_img(r["id"], "r", r["promptImage"])
        if "noteImage" in r:
            info["noteFile"] = save_img(r["id"], "n", r["noteImage"])
        info["extra"] = e
        out["rules"].append(info)
    return out

if __name__ == "__main__":
    text = sys.argv[1] if len(sys.argv) > 1 else "hellosanity-test-123"
    c, d = sess()
    sid = d.get("sessionId")
    print("SESSION", c, {k: v for k, v in d.items() if k != "text"})
    c, r = ev(sid, text)
    print("EVAL", c, json.dumps(summarize(r), indent=1)[:3000])
