import json, base64, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api import post

SID = "8315619e-7f43-4d25-a6b7-4e0565db69b7"
OUT = os.path.dirname(os.path.abspath(__file__)) + "/imgs"
os.makedirs(OUT, exist_ok=True)

def chars(t):
    return [{"char": c} for c in t]

def evaluate(sid, edits, delta=True):
    return post("/sanity/api/evaluate", {"sessionId": sid, "edits": edits, "delta": delta})

def dump_rules(resp, prefix="r"):
    rules = resp.get("rules") or []
    print(json.dumps({k: v for k, v in resp.items() if k != "rules"}, indent=1))
    for r in rules:
        extra = dict(r.get("extra") or {})
        # summarize big data URLs
        def short(v):
            if isinstance(v, str) and v.startswith("data:"):
                return v[:40] + f"...({len(v)})"
            if isinstance(v, dict):
                return {kk: short(vv) for kk, vv in v.items()}
            if isinstance(v, list):
                return [short(x) for x in v]
            return v
        print("\n=== RULE", r.get("id"), "kind=", r.get("kind"), "passed=", r.get("passed"))
        print("  extra:", json.dumps(short(extra))[:1000])
        for k in ("promptImage", "noteImage"):
            v = r.get(k)
            if isinstance(v, str) and v.startswith("data:image"):
                hdr, b64 = v.split(",", 1)
                ext = "png" if "png" in hdr else "jpg"
                fn = f"{OUT}/{prefix}{r.get('id'):02d}_{k}.{ext}"
                open(fn, "wb").write(base64.b64decode(b64))
                print("  saved", fn, len(v))
    return rules

if __name__ == "__main__":
    text = sys.argv[1] if len(sys.argv) > 1 else "hellosanity-test-123"
    c, d = evaluate(SID, [chars(text)])
    print("HTTP", c)
    if isinstance(d, dict):
        dump_rules(d)
    else:
        print(d)
